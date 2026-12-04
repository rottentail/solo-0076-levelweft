# 等纹 · 等值线印版工作台

等纹供插画作者把程序化标量场制成二维等值线图版。用内置版样起稿，在浏览器调整分量、采样密度、留白窗和落墨，检查实际生成笔迹的格点，再下载同一配方的可编辑 SVG 和 RGB PNG。

## 开始制版

需要 Python 3.10 或更高版本和现代浏览器。项目只使用 Python 标准库和浏览器原生接口，无需安装包。

```sh
python3 -m levelweft serve --port 8776
```

在浏览器打开 `http://127.0.0.1:8776`。左侧选叠潮、风脊或穿窗。修改配方后点击「生成校样」。点击画面或填写场坐标可以查看格边连线，点击等值级会以同一坐标重查。纸边留白在取景外。

「保存配方」和两个导出按钮均使用屏幕上最后生成的校样。此时左侧如仍有待制版修改，状态会提示。保存的 JSON 可以重新载入，版号标记对应的规范化输入。关闭页面前可把需要保留的配方保存为文件。

## 独立成像与核对

```sh
python3 -m levelweft examples
python3 -m levelweft report --example crosswind
python3 -m levelweft probe --example cutglass --point -0.35 -0.45 --index 4
python3 -m levelweft render --example undertow --format svg --output /tmp/levelweft.svg
python3 -m levelweft render --recipe examples/cutglass.json --format png --output /tmp/levelweft.png
```

HTTP 路径前缀是 `/levelweft/api`。`GET /examples` 列出版样，`GET /examples/{id}` 取配方。`POST /proof` 接收配方，返回规范化配方、投影、逐等值级统计及 SVG。`POST /probe` 接收 `{"recipe": 配方, "probe":{"point":[横,纵],"threshold_index":0}}`。`POST /recipe` 校验并规范化配方。`POST /print.svg` 和 `POST /print.png` 接收同样的配方并直接返回成像文件。

查看 `examples/*.json` 获取可运行输入。场分量类型是 `ripple`（涟漪）、`ridge`（高斯山脊）、`slope`（坡面）和 `wave`（平面波）。`bounds`、`view` 用 `[左, 上, 右, 下]` 表示，`grid` 是格点列数、行数，`sheet` 是像素宽、高、边距。`view: null` 使用全幅。`windows` 条目使用 `x`、`y`、`radius`；`ink` 记录纸色、浅墨、深墨、像素线宽及加深周期。详细坐标、退化约定和配额见 `PROJECT_SPEC.md`。

## 构建与生产流程演示

```sh
python3 -m compileall -q levelweft examples
python3 -m examples.walkthrough --list
python3 -m examples.walkthrough probe
python3 -m examples.walkthrough png
```

演示程序走真实 HTTP / 成像入口，打印正常结果及相关边界案例。正式自动化测试延后，项目当前使用可复算的生产流程验证。
