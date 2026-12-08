package main

import (
	"go/ast"
	"go/token"
	"go/types"
)

// containsReference 判断值是否携带可能被修改的共享引用。
// [参数] kind：Go 类型；seen：已访问类型。
// [返回] 是否包含指针、容器或其他引用。
// 最近修改时间：2026-12-01 保守识别包级状态逸出。
func containsReference(kind types.Type, seen map[types.Type]bool) bool {
	if kind == nil || seen[kind] {
		return false
	}
	seen[kind] = true
	switch value := kind.Underlying().(type) {
	case *types.Pointer, *types.Map, *types.Slice, *types.Chan, *types.Interface, *types.Signature:
		return true
	case *types.Array:
		return containsReference(value.Elem(), seen)
	case *types.Struct:
		for i := 0; i < value.NumFields(); i++ {
			if containsReference(value.Field(i).Type(), seen) {
				return true
			}
		}
	}
	return false
}

// recordGlobalWrite 记录表达式关联的模块内包级变量。
// [参数] expr：可能写入或逸出的表达式；context：来源位置及调用方。
// [返回] 无。
// 最近修改时间：2026-12-01 使用类型绑定排除局部同名变量。
func (collector declarationCollector) recordGlobalWrite(expr ast.Expr, context use) {
	ast.Inspect(expr, func(node ast.Node) bool {
		id, ok := node.(*ast.Ident)
		if !ok {
			return true
		}
		variable, ok := collector.info.Uses[id].(*types.Var)
		if !ok || variable.Pkg() == nil || variable.Parent() != variable.Pkg().Scope() {
			return true
		}
		w := collector.workspace
		if w.localPackage(variable.Pkg().Path()) == variable.Pkg().Path() {
			return true
		}
		position := w.fileSet.Position(id.Pos())
		context.Location = location{File: context.Origin.File, Line: position.Line, Column: position.Column}
		key := w.localPackage(variable.Pkg().Path()) + "." + variable.Name()
		collector.result.GlobalWrites[key] = append(collector.result.GlobalWrites[key], context)
		return true
	})
}

// collectGlobalWrites 发现直接写入及无法证明安全的引用逸出。
// [参数] body：函数体；context：来源位置及调用方。
// [返回] 无。
// 最近修改时间：2026-12-01 覆盖单调用方的共享可变状态。
func (collector declarationCollector) collectGlobalWrites(body *ast.BlockStmt, context use) {
	if body == nil {
		return
	}
	escape := func(expr ast.Expr) {
		if containsReference(collector.info.TypeOf(expr), map[types.Type]bool{}) && globalBase(expr, collector.info) != nil {
			collector.recordGlobalWrite(globalBase(expr, collector.info), context)
		}
	}
	ast.Inspect(body, func(node ast.Node) bool {
		switch item := node.(type) {
		case *ast.AssignStmt:
			for _, expr := range item.Lhs {
				if base := globalBase(expr, collector.info); base != nil {
					collector.recordGlobalWrite(base, context)
				}
			}
			for _, expr := range item.Rhs {
				escape(expr)
			}
		case *ast.IncDecStmt:
			if base := globalBase(item.X, collector.info); base != nil {
				collector.recordGlobalWrite(base, context)
			}
		case *ast.SendStmt:
			if base := globalBase(item.Chan, collector.info); base != nil {
				collector.recordGlobalWrite(base, context)
			}
		case *ast.UnaryExpr:
			if item.Op == token.AND || item.Op == token.ARROW {
				if base := globalBase(item.X, collector.info); base != nil {
					collector.recordGlobalWrite(base, context)
				}
			}
		case *ast.ReturnStmt:
			for _, expr := range item.Results {
				escape(expr)
			}
		case *ast.ValueSpec:
			for _, expr := range item.Values {
				escape(expr)
			}
		case *ast.RangeStmt:
			collector.collectRangeEscape(item, context)
		case *ast.CallExpr:
			collector.collectCallEscapes(item, context)
		}
		return true
	})
}

// collectRangeEscape 识别遍历时交出的可变元素及通道接收。
// [参数] loop：遍历语句；context：来源位置及调用方。
// [返回] 无。
// 最近修改时间：2026-12-01 防止遍历复制引用后修改共享状态。
func (collector declarationCollector) collectRangeEscape(loop *ast.RangeStmt, context use) {
	if loop.Tok == token.ASSIGN {
		for _, target := range []ast.Expr{loop.Key, loop.Value} {
			if target != nil {
				if base := globalBase(target, collector.info); base != nil {
					collector.recordGlobalWrite(base, context)
				}
			}
		}
	}
	base := globalBase(loop.X, collector.info)
	kind := collector.info.TypeOf(loop.X)
	if base == nil || kind == nil {
		return
	}
	var element types.Type
	switch value := kind.Underlying().(type) {
	case *types.Map:
		if rangeVariableUsed(loop.Key) && containsReference(value.Key(), map[types.Type]bool{}) {
			collector.recordGlobalWrite(base, context)
		}
		element = value.Elem()
	case *types.Slice:
		element = value.Elem()
	case *types.Array:
		element = value.Elem()
	case *types.Chan:
		collector.recordGlobalWrite(base, context)
	}
	if rangeVariableUsed(loop.Value) && containsReference(element, map[types.Type]bool{}) {
		collector.recordGlobalWrite(base, context)
	}
}

// collectCallEscapes 检查函数入参和可变方法接收者。
// [参数] call：调用；context：来源。
// [返回] 无。
// 最近修改时间：2026-12-08 跳过确定只读的包级函数调用，消除只读传参误报。
func (collector declarationCollector) collectCallEscapes(call *ast.CallExpr, context use) {
	if name, ok := call.Fun.(*ast.Ident); ok {
		if builtin, ok := collector.info.Uses[name].(*types.Builtin); ok && (builtin.Name() == "len" || builtin.Name() == "cap") {
			return
		}
	}
	if isReadOnlyCall(call, collector.info) {
		return
	}
	for _, arg := range call.Args {
		if base := globalBase(arg, collector.info); base != nil && containsReference(collector.info.TypeOf(arg), map[types.Type]bool{}) {
			collector.recordGlobalWrite(base, context)
		}
	}
	if selector, ok := call.Fun.(*ast.SelectorExpr); ok {
		if selection := collector.info.Selections[selector]; selection != nil {
			if fn, ok := selection.Obj().(*types.Func); ok && fn.Signature().Recv() != nil {
				if containsReference(fn.Signature().Recv().Type(), map[types.Type]bool{}) {
					if base := globalBase(selector.X, collector.info); base != nil {
						collector.recordGlobalWrite(base, context)
					}
				}
			}
		}
	}
}

// calledPackageFunction 取出包级函数调用对应的函数对象，排除方法与内置函数。
// [参数] call：调用表达式；info：类型绑定。
// [返回] 包级函数；方法、内置函数或无法识别时返回 nil。
// 最近修改时间：2026-12-08 为只读白名单提供函数身份。
func calledPackageFunction(call *ast.CallExpr, info *types.Info) *types.Func {
	var fn *types.Func
	switch fun := call.Fun.(type) {
	case *ast.Ident:
		fn, _ = info.Uses[fun].(*types.Func)
	case *ast.SelectorExpr:
		fn, _ = info.Uses[fun.Sel].(*types.Func)
	}
	if fn == nil || fn.Pkg() == nil || fn.Signature().Recv() != nil {
		return nil
	}
	return fn
}

// isReadOnlyCall 判断调用是否命中只读白名单。
// [参数] call：调用表达式；info：类型绑定。
// [返回] 命中返回 true，调用方据此跳过实参逸出判定。
// 最近修改时间：2026-12-08 建立函数级只读白名单。
func isReadOnlyCall(call *ast.CallExpr, info *types.Info) bool {
	fn := calledPackageFunction(call, info)
	if fn == nil {
		return false
	}
	_, ok := readOnlyPackageFunctions[fn.Pkg().Path()+"."+fn.Name()]
	return ok
}

// readOnlyPackageFunctions 收录确定不修改实参指向数据的包级函数。
// 键为「包路径.函数名」。会改写实参内容的函数一律不收录、继续阻断，
// 例如 sort.Sort、sort.Ints、json.Unmarshal、errors.As。
var readOnlyPackageFunctions = map[string]struct{}{
	"fmt.Print":    {},
	"fmt.Printf":   {},
	"fmt.Println":  {},
	"fmt.Sprint":   {},
	"fmt.Sprintf":  {},
	"fmt.Sprintln": {},
	"fmt.Errorf":   {},
	"fmt.Sscanf":   {},

	"log.Print":   {},
	"log.Printf":  {},
	"log.Println": {},
	"log.Fatal":   {},
	"log.Fatalf":  {},
	"log.Fatalln": {},
	"log.Panic":   {},
	"log.Panicf":  {},
	"log.Panicln": {},

	"strings.Join":         {},
	"strings.Split":        {},
	"strings.SplitN":       {},
	"strings.Contains":     {},
	"strings.ContainsAny":  {},
	"strings.ContainsRune": {},
	"strings.HasPrefix":    {},
	"strings.HasSuffix":    {},
	"strings.Count":        {},
	"strings.Index":        {},
	"strings.LastIndex":    {},
	"strings.Replace":      {},
	"strings.ReplaceAll":   {},
	"strings.ToUpper":      {},
	"strings.ToLower":      {},
	"strings.TrimSpace":    {},
	"strings.TrimPrefix":   {},
	"strings.TrimSuffix":   {},
	"strings.Fields":       {},
	"strings.NewReader":    {},

	"strconv.Itoa":        {},
	"strconv.Atoi":        {},
	"strconv.FormatInt":   {},
	"strconv.FormatFloat": {},
	"strconv.FormatBool":  {},
	"strconv.ParseInt":    {},
	"strconv.ParseFloat":  {},
	"strconv.Quote":       {},
	"strconv.Unquote":     {},

	"encoding/json.Marshal": {},
	"encoding/json.Valid":   {},

	"errors.Is":     {},
	"errors.New":    {},
	"errors.Unwrap": {},

	"sort.Search":        {},
	"sort.IsSorted":      {},
	"sort.SliceIsSorted": {},
}
