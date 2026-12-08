package main

import (
	"go/ast"
	"go/types"
)

// globalBase 提取赋值或引用表达式的根，不把索引值当作写入目标。
// [参数] expr：待检查表达式；info：类型绑定。
// [返回] 根标识符；非直接引用返回空。
// 最近修改时间：2026-12-01 排除索引表达式里的只读变量。
func globalBase(expr ast.Expr, info *types.Info) *ast.Ident {
	switch value := expr.(type) {
	case *ast.Ident:
		return value
	case *ast.SelectorExpr:
		if variable, ok := info.Uses[value.Sel].(*types.Var); ok && variable.Pkg() != nil && variable.Parent() == variable.Pkg().Scope() {
			return value.Sel
		}
		return globalBase(value.X, info)
	case *ast.IndexExpr:
		return globalBase(value.X, info)
	case *ast.SliceExpr:
		return globalBase(value.X, info)
	case *ast.TypeAssertExpr:
		return globalBase(value.X, info)
	case *ast.StarExpr:
		return globalBase(value.X, info)
	case *ast.ParenExpr:
		return globalBase(value.X, info)
	}
	return nil
}

// rangeVariableUsed 判断遍历键或值是否被接收。
// [参数] expr：遍历键或值。
// [返回] 空缺和空标识符不算接收。
// 最近修改时间：2026-12-01 避免未接收引用被误判为逸出。
func rangeVariableUsed(expr ast.Expr) bool {
	if expr == nil {
		return false
	}
	identifier, ok := expr.(*ast.Ident)
	return !ok || identifier.Name != "_"
}
