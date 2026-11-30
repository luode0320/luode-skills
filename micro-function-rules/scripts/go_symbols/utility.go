package main

import (
	"go/ast"
	"go/token"
	"go/types"
)

// utilitySafe 检查函数是否属于可保守识别的无副作用表达式。
// [参数] fn：函数声明；info：类型绑定信息。
// [返回] 未发现函数调用、共享状态或赋值副作用时返回真。
// 最近修改时间：2026-11-30 限定工具函数自动识别范围。
func utilitySafe(fn *ast.FuncDecl, info *types.Info) bool {
	if fn.Body == nil {
		return false
	}
	safe := true
	ast.Inspect(fn.Body, func(node ast.Node) bool {
		switch value := node.(type) {
		case *ast.CallExpr, *ast.GoStmt, *ast.DeferStmt, *ast.SendStmt, *ast.IncDecStmt:
			safe = false
		case *ast.AssignStmt:
			if value.Tok != token.DEFINE {
				safe = false
			}
		case *ast.UnaryExpr:
			if value.Op == token.ARROW {
				safe = false
			}
		case *ast.Ident:
			if variable, ok := info.Uses[value].(*types.Var); ok && variable.Pkg() != nil && variable.Parent() == variable.Pkg().Scope() {
				safe = false
			}
		}
		return safe
	})
	return safe
}
