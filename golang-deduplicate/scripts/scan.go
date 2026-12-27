// Command scan lists duplicate function and struct candidates in Go code. Stdlib only.
// Output is leads, not verdicts.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"go/ast"
	"go/parser"
	"go/printer"
	"go/scanner"
	"go/token"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
)

type Member struct {
	Name   string `json:"name"`
	Loc    string `json:"loc"`
	Tokens int    `json:"tokens"`
	exact  string
	shape  string
	grams  map[string]bool
}

type Cluster struct {
	Kind       string    `json:"kind"`
	Similarity float64   `json:"similarity"`
	Redundant  int       `json:"redundant_tokens"`
	Members    []*Member `json:"members"`
}

var generated = regexp.MustCompile(`(?m)^// Code generated .* DO NOT EDIT\.$`)

func normalise(src []byte, self string) (exact, shape []string) {
	fset := token.NewFileSet()
	var s scanner.Scanner
	s.Init(fset.AddFile("", fset.Base(), len(src)), src, nil, 0)
	var toks []token.Token
	for {
		_, t, lit := s.Scan()
		if t == token.EOF {
			break
		}
		if t == token.SEMICOLON {
			continue
		}
		if lit == "" {
			lit = t.String()
		}
		if lit == self {
			lit = "_SELF_"
		}
		toks, exact = append(toks, t), append(exact, lit)
	}
	for i, t := range toks {
		called := i+1 < len(toks) && toks[i+1] == token.LPAREN
		member := i > 0 && toks[i-1] == token.PERIOD
		switch {
		case t.IsLiteral() && t != token.IDENT:
			shape = append(shape, "LIT")
		case t == token.IDENT && !called && !member:
			shape = append(shape, "ID")
		default:
			shape = append(shape, exact[i])
		}
	}
	return exact, shape
}

func main() {
	minTokens := flag.Int("min-tokens", 30, "ignore smaller functions for clustering")
	threshold := flag.Float64("similarity", 0.75, "near-duplicate Jaccard threshold")
	tests := flag.Bool("tests", false, "include _test.go files")
	out := flag.String("out", "/tmp/dedupe", "output directory")
	flag.Parse()
	root := "."
	if flag.NArg() > 0 {
		root = flag.Arg(0)
	}

	var funcs []*Member
	var inventory, failed []string
	structs, names := map[string][]string{}, map[string]map[string]bool{}
	files := 0

	err := filepath.WalkDir(root, func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		n := d.Name()
		if d.IsDir() {
			if path != root &&
				(n == "vendor" || n == "testdata" || strings.HasPrefix(n, ".") || strings.HasPrefix(n, "_")) {
				return filepath.SkipDir
			}
			return nil
		}
		if !strings.HasSuffix(n, ".go") || (!*tests && strings.HasSuffix(n, "_test.go")) {
			return nil
		}
		src, err := os.ReadFile(path)
		if err != nil {
			return err
		}
		if generated.Match(src) {
			return nil
		}
		fset := token.NewFileSet()
		file, err := parser.ParseFile(fset, path, src, 0)
		if err != nil {
			failed = append(failed, err.Error())
			return nil
		}
		files++
		rel, _ := filepath.Rel(root, path)
		loc := func(p token.Pos) string { return fmt.Sprintf("%s:%d", rel, fset.Position(p).Line) }
		ast.Inspect(file, func(node ast.Node) bool {
			switch x := node.(type) {
			case *ast.FuncDecl:
				if x.Body == nil {
					return false
				}
				var sig strings.Builder
				_ = printer.Fprint(&sig, fset, &ast.FuncDecl{Recv: x.Recv, Name: x.Name, Type: x.Type})
				l := loc(x.Pos())
				inventory = append(
					inventory,
					l+"\t"+x.Name.Name+"\t"+strings.Join(strings.Fields(sig.String()), " "),
				)
				if x.Recv == nil && x.Name.Name != "main" && x.Name.Name != "init" {
					if names[x.Name.Name] == nil {
						names[x.Name.Name] = map[string]bool{}
					}
					names[x.Name.Name][l] = true
				}
				start := x.Type.Params.Pos()
				if x.Type.TypeParams != nil {
					start = x.Type.TypeParams.Pos()
				}
				exact, shape := normalise(
					src[fset.Position(start).Offset:fset.Position(x.End()).Offset],
					x.Name.Name,
				)
				if len(exact) < *minTokens {
					return true
				}
				m := &Member{
					Name:   x.Name.Name,
					Loc:    l,
					Tokens: len(exact),
					exact: strings.Join(
						exact,
						"\x00",
					),
					shape: strings.Join(shape, "\x00"),
					grams: map[string]bool{},
				}
				for i := 0; i+5 <= len(shape); i++ {
					m.grams[strings.Join(shape[i:i+5], " ")] = true
				}
				funcs = append(funcs, m)
			case *ast.TypeSpec:
				if st, ok := x.Type.(*ast.StructType); ok && st.Fields.NumFields() >= 3 {
					var fields []string
					for _, f := range st.Fields.List {
						var b strings.Builder
						_ = printer.Fprint(&b, fset, f.Type)
						if len(f.Names) == 0 {
							fields = append(fields, b.String())
						}
						for _, id := range f.Names {
							fields = append(fields, id.Name+" "+b.String())
						}
					}
					sort.Strings(fields)
					key := strings.Join(fields, "; ")
					structs[key] = append(structs[key], loc(x.Pos())+" "+x.Name.Name)
				}
			}
			return true
		})
		return nil
	})
	check(err)

	var clusters []Cluster
	used := map[*Member]bool{}
	emit := func(kind string, score float64, ms []*Member) {
		total, largest := 0, 0
		for _, m := range ms {
			total, largest = total+m.Tokens, max(largest, m.Tokens)
		}
		clusters = append(clusters, Cluster{kind, score, total - largest, ms})
	}
	group := func(kind string, key func(*Member) string) {
		g := map[string][]*Member{}
		for _, f := range funcs {
			if !used[f] {
				g[key(f)] = append(g[key(f)], f)
			}
		}
		for _, ms := range g {
			if len(ms) > 1 {
				emit(kind, 1, ms)
				for _, m := range ms {
					used[m] = true
				}
			}
		}
	}
	group("exact", func(m *Member) string { return m.exact })
	group("renamed", func(m *Member) string { return m.shape })
	for i, a := range funcs {
		for _, b := range funcs[i+1:] {
			small, big := min(len(a.grams), len(b.grams)), max(len(a.grams), len(b.grams))
			if used[a] || used[b] || big == 0 || float64(small)/float64(big) < *threshold {
				continue
			}
			shared := 0
			for g := range a.grams {
				if b.grams[g] {
					shared++
				}
			}
			if s := float64(shared) / float64(len(a.grams)+len(b.grams)-shared); s >= *threshold {
				emit("near", s, []*Member{a, b})
			}
		}
	}
	sort.SliceStable(
		clusters,
		func(i, j int) bool { return clusters[i].Redundant > clusters[j].Redundant },
	)

	sameName := map[string][]string{}
	for n, locs := range names {
		if len(locs) > 1 {
			for l := range locs {
				sameName[n] = append(sameName[n], l)
			}
			sort.Strings(sameName[n])
		}
	}
	for k, v := range structs {
		if len(v) < 2 {
			delete(structs, k)
		}
	}
	check(os.MkdirAll(*out, 0o755))
	data, err := json.MarshalIndent(map[string]any{"clusters": clusters, "same_name": sameName,
		"duplicate_structs": structs, "parse_errors": failed}, "", " ")
	check(err)
	check(os.WriteFile(filepath.Join(*out, "clusters.json"), data, 0o644))
	check(
		os.WriteFile(
			filepath.Join(*out, "inventory.tsv"),
			[]byte(strings.Join(inventory, "\n")+"\n"),
			0o644,
		),
	)
	fmt.Printf(
		"%d files, %d functions, %d parse errors\n%d clusters, %d repeated names, %d duplicate structs -> %s\n",
		files,
		len(inventory),
		len(failed),
		len(clusters),
		len(sameName),
		len(structs),
		*out,
	)
	for _, c := range clusters[:min(30, len(clusters))] {
		var w []string
		for _, m := range c.Members {
			w = append(w, m.Loc+" "+m.Name)
		}
		fmt.Printf("  [%s %.2f] %s\n", c.Kind, c.Similarity, strings.Join(w, ", "))
	}
}

func check(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
