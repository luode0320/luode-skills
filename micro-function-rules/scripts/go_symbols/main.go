package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
)

// main 输出当前 Go 构建范围内的类型化符号与引用。
// [参数] 无，项目路径通过 root 参数指定。
// [返回] 无，失败时退出码为 2。
// 最近修改时间：2026-11-30 新增符号盘点入口。
func main() {
	root := flag.String("root", ".", "Go 模块根目录")
	file := flag.String("file", "", "单个 Go 源文件")
	flag.Parse()
	if *file != "" {
		data, err := fileDeclarations(*file)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		if err := json.NewEncoder(os.Stdout).Encode(data); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		return
	}
	data, err := inventory(*root)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
	if err := json.NewEncoder(os.Stdout).Encode(data); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
}
