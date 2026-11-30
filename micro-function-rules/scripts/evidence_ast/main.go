package main

import (
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"go/ast"
	"go/format"
	"go/parser"
	"go/token"
	"os"
	"path/filepath"
	"strconv"
	"strings"
)

// alias 查找导入路径对应的包别名。
// [参数] file：Go 文件；path：导入路径。
// [返回] 别名。
// 最近修改时间：2026-11-30 核对入口包。
func alias(file *ast.File, path string) string {
	for _, item := range file.Imports {
		value, _ := strconv.Unquote(item.Path.Value)
		if value == path {
			if item.Name != nil {
				return item.Name.Name
			}
			parts := strings.Split(path, "/")
			return parts[len(parts)-1]
		}
	}
	return ""
}

// call 检查入口调用并提取常量实参。
// [参数] expr：调用表达式；wanted：目标入口。
// [返回] 标准化实参与是否匹配。
// 最近修改时间：2026-11-30 对照旧新输入。
func call(expr ast.Expr, wanted target) ([]string, bool) {
	fn, ok := expr.(*ast.CallExpr)
	if !ok || fn.Ellipsis.IsValid() {
		return nil, false
	}
	selector, ok := fn.Fun.(*ast.SelectorExpr)
	if !ok {
		return nil, false
	}
	id, ok := selector.X.(*ast.Ident)
	if !ok || id.Name != wanted.pkg || selector.Sel.Name != wanted.name {
		return nil, false
	}
	args := []string{}
	for _, arg := range fn.Args {
		switch value := arg.(type) {
		case *ast.BasicLit:
		case *ast.Ident:
			if value.Name != "true" && value.Name != "false" && value.Name != "nil" {
				return nil, false
			}
		case *ast.UnaryExpr:
			literal, yes := value.X.(*ast.BasicLit)
			if !yes || value.Op != token.SUB || (literal.Kind != token.INT && literal.Kind != token.FLOAT && literal.Kind != token.IMAG) {
				return nil, false
			}
		default:
			return nil, false
		}
		var out bytes.Buffer
		if format.Node(&out, token.NewFileSet(), arg) != nil {
			return nil, false
		}
		args = append(args, out.String())
	}
	return args, true
}

// validTest 判断测试是否直接断言目标入口。
// [参数] fn：测试声明；wanted：目标入口。
// [返回] 是否可证明。
// 最近修改时间：2026-11-30 检查直接断言。
func validTest(fn *ast.FuncDecl, wanted target) bool {
	if fn.Body == nil || len(fn.Body.List) != 1 || fn.Type.Params == nil || len(fn.Type.Params.List) != 1 || len(fn.Type.Params.List[0].Names) != 1 {
		return false
	}
	arg := fn.Type.Params.List[0].Names[0].Name
	check, ok := fn.Body.List[0].(*ast.IfStmt)
	if !ok || check.Init != nil || check.Else != nil || len(check.Body.List) != 1 {
		return false
	}
	binary, ok := check.Cond.(*ast.BinaryExpr)
	if !ok || (binary.Op != token.NEQ && binary.Op != token.EQL) {
		return false
	}
	if _, ok := call(binary.X, wanted); !ok {
		return false
	}
	if _, ok := binary.Y.(*ast.BasicLit); !ok {
		return false
	}
	stmt, ok := check.Body.List[0].(*ast.ExprStmt)
	if !ok {
		return false
	}
	fail, ok := stmt.X.(*ast.CallExpr)
	if !ok {
		return false
	}
	selector, ok := fail.Fun.(*ast.SelectorExpr)
	if !ok {
		return false
	}
	id, ok := selector.X.(*ast.Ident)
	return ok && id.Name == arg && (selector.Sel.Name == "Fatal" || selector.Sel.Name == "Fatalf" || selector.Sel.Name == "Error" || selector.Sel.Name == "Errorf")
}

// validMain 判断样本是否直接输出目标入口。
// [参数] fn：main 声明；wanted：目标入口。
// [返回] 标准化实参与是否可证明。
// 最近修改时间：2026-11-30 检查输出依赖。
func validMain(fn *ast.FuncDecl, wanted target) ([]string, bool) {
	if fn.Body == nil || len(fn.Body.List) != 1 || wanted.formatter == "" {
		return nil, false
	}
	stmt, ok := fn.Body.List[0].(*ast.ExprStmt)
	if !ok {
		return nil, false
	}
	outer, ok := stmt.X.(*ast.CallExpr)
	if !ok || len(outer.Args) != 1 {
		return nil, false
	}
	selector, ok := outer.Fun.(*ast.SelectorExpr)
	if !ok {
		return nil, false
	}
	id, ok := selector.X.(*ast.Ident)
	if !ok || id.Name != wanted.formatter || (selector.Sel.Name != "Print" && selector.Sel.Name != "Println") {
		return nil, false
	}
	return call(outer.Args[0], wanted)
}

// main 读取源码并检查目标函数。
// [参数] 无。
// [返回] 无。
// 最近修改时间：2026-11-30 提供语法证据入口。
func main() {
	path := flag.String("file", "", "Go 文件")
	name := flag.String("function", "", "函数名")
	importPath := flag.String("import", "", "入口所在包")
	entry := flag.String("entry", "", "入口名")
	mode := flag.String("mode", "", "test 或 main")
	category := flag.String("category", "", "测试类别")
	flag.Parse()
	files, err := filepath.Glob(*path)
	if err != nil || len(files) == 0 {
		fmt.Fprintln(os.Stderr, "找不到源码文件")
		os.Exit(1)
	}
	matches := 0
	var args []string
	for _, path := range files {
		f, err := parser.ParseFile(token.NewFileSet(), path, nil, parser.ParseComments)
		if err != nil {
			fmt.Fprintln(os.Stderr, "解析失败")
			os.Exit(1)
		}
		pkg := alias(f, *importPath)
		for _, decl := range f.Decls {
			fn, ok := decl.(*ast.FuncDecl)
			if !ok || fn.Name.Name != *name {
				continue
			}
			if pkg == "" || pkg == "." || pkg == "_" {
				fmt.Fprintln(os.Stderr, "入口包无法确定")
				os.Exit(1)
			}
			wanted := target{pkg: pkg, name: *entry, formatter: alias(f, "fmt")}
			valid := *mode == "test" && validTest(fn, wanted) && validCategory(f, categoryCheck{test: fn, category: *category})
			if *mode == "main" {
				args, valid = validMain(fn, wanted)
			}
			if valid {
				matches++
			} else {
				fmt.Fprintln(os.Stderr, "无法证明入口调用与断言或输出的关系")
				os.Exit(1)
			}
		}
	}
	if matches != 1 {
		fmt.Fprintln(os.Stderr, "函数缺失或不唯一")
		os.Exit(1)
	}
	if *mode == "main" {
		json.NewEncoder(os.Stdout).Encode(args)
	}
}
