package main

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
	"os/exec"
	"strings"
)

// isProductionPackage 排除项目根测试与规则资产目录。
// [参数] module：模块名；path：包导入路径。
// [返回] 是否属于需要检查的生产包。
// 最近修改时间：2026-12-01 统一发现与类型导出时的范围。
func isProductionPackage(module, path string) bool {
	relative := strings.TrimPrefix(path, module+"/")
	return path != "" && relative != "test" && relative != "skills" && !strings.HasPrefix(relative, "test/") && !strings.HasPrefix(relative, "skills/")
}

// productionPackages 在执行编译前发现生产包并排除测试样本。
// [参数] root：模块根目录；module：模块名。
// [返回] 生产包导入路径及发现错误。
// 最近修改时间：2026-12-01 避免历史样本按当前生产接口编译。
func productionPackages(root, module string) ([]string, error) {
	command := exec.Command("go", "list", "-e", "-json", "./...")
	command.Dir = root
	command.Stderr = os.Stderr
	output, err := command.StdoutPipe()
	if err != nil {
		return nil, err
	}
	if err := command.Start(); err != nil {
		return nil, err
	}
	packages, decodeErr := decodeProductionPackages(json.NewDecoder(output), module)
	if decodeErr != nil {
		output.Close()
	}
	commandErr := command.Wait()
	if decodeErr != nil {
		return nil, decodeErr
	}
	if commandErr != nil {
		return nil, fmt.Errorf("Go 生产包发现失败：%w", commandErr)
	}
	if len(packages) == 0 {
		return nil, fmt.Errorf("Go 模块 %s 的生产扫描范围为空", module)
	}
	return packages, nil
}

// decodeProductionPackages 解析发现阶段的包并保留生产路径。
// [参数] decoder：Go 包清单；module：模块名。
// [返回] 生产包路径及解析错误。
// 最近修改时间：2026-12-01 在类型导出前排除测试包。
func decodeProductionPackages(decoder *json.Decoder, module string) ([]string, error) {
	var packages []string
	for {
		var pkg goPackage
		if err := decoder.Decode(&pkg); err != nil {
			if err == io.EOF {
				return packages, nil
			}
			return nil, fmt.Errorf("解析 Go 生产包清单失败：%w", err)
		}
		if isProductionPackage(module, pkg.ImportPath) {
			packages = append(packages, pkg.ImportPath)
		}
	}
}
