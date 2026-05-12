/**
 * 知乎灵感引擎 - 分享PPT生成脚本
 * 使用: node create_ppt.js
 */
const pptxgen = require("pptxgenjs");

// 创建演示文稿
let pres = new pptxgen();
pres.layout = 'LAYOUT_16x9';
pres.title = '知乎灵感引擎 - AI赋能内容创作';
pres.author = 'AI Assistant';

// 配色方案 - Teal Trust (科技感)
const COLORS = {
  primary: "028090",      // 深青色
  secondary: "00A896",    // 绿色
  accent: "02C39A",       // 薄荷绿
  dark: "1A1A2E",         // 深色背景
  light: "F8F9FA",        // 浅色背景
  text: "2D3748",         // 正文文字
  lightText: "FFFFFF",     // 浅色文字
  muted: "718096",         // 灰色文字
};

// ============================================
// Slide 1: 封面
// ============================================
let slide1 = pres.addSlide();
slide1.background = { color: COLORS.dark };

// 装饰圆形
slide1.addShape(pres.shapes.OVAL, {
  x: -1.5, y: -1, w: 4, h: 4,
  fill: { color: COLORS.primary, transparency: 70 }
});
slide1.addShape(pres.shapes.OVAL, {
  x: 7.5, y: 3.5, w: 4, h: 4,
  fill: { color: COLORS.secondary, transparency: 60 }
});

// 主标题
slide1.addText("🧠 知乎灵感引擎", {
  x: 0.5, y: 1.8, w: 9, h: 1,
  fontSize: 48, fontFace: "Arial", bold: true,
  color: COLORS.lightText, align: "center"
});

// 副标题
slide1.addText("AI 赋能内容创作，从灵感到发布的一站式解决方案", {
  x: 0.5, y: 2.9, w: 9, h: 0.6,
  fontSize: 20, fontFace: "Arial",
  color: COLORS.accent, align: "center"
});

// 底部信息
slide1.addShape(pres.shapes.RECTANGLE, {
  x: 3, y: 4.8, w: 4, h: 0.05,
  fill: { color: COLORS.accent }
});

slide1.addText("让AI成为你的创作助手", {
  x: 0.5, y: 5.0, w: 9, h: 0.4,
  fontSize: 14, fontFace: "Arial",
  color: COLORS.muted, align: "center"
});

// ============================================
// Slide 2: 痛点分析
// ============================================
let slide2 = pres.addSlide();
slide2.background = { color: COLORS.light };

// 标题
slide2.addText("😩 创作者的困扰", {
  x: 0.5, y: 0.4, w: 9, h: 0.7,
  fontSize: 36, fontFace: "Arial", bold: true,
  color: COLORS.primary, margin: 0
});

// 痛点卡片
const painPoints = [
  { icon: "🤔", title: "选题困难", desc: "不知道写什么，犹豫不决" },
  { icon: "📝", title: "结构混乱", desc: "有想法但写出来逻辑不清" },
  { icon: "🤖", title: "AI味太重", desc: "生成的内容生硬、不自然" },
  { icon: "⚖️", title: "观点片面", desc: "只从单一角度分析，缺乏深度" },
];

painPoints.forEach((point, i) => {
  const x = 0.5 + (i % 2) * 4.7;
  const y = 1.4 + Math.floor(i / 2) * 1.9;

  // 卡片背景
  slide2.addShape(pres.shapes.RECTANGLE, {
    x: x, y: y, w: 4.3, h: 1.6,
    fill: { color: "FFFFFF" },
    shadow: { type: "outer", color: "000000", blur: 8, offset: 2, angle: 135, opacity: 0.1 }
  });

  // 左侧色条
  slide2.addShape(pres.shapes.RECTANGLE, {
    x: x, y: y, w: 0.08, h: 1.6,
    fill: { color: COLORS.primary }
  });

  // 图标
  slide2.addText(point.icon, {
    x: x + 0.3, y: y + 0.3, w: 0.8, h: 0.8,
    fontSize: 36
  });

  // 标题
  slide2.addText(point.title, {
    x: x + 1.1, y: y + 0.25, w: 3, h: 0.5,
    fontSize: 18, fontFace: "Arial", bold: true,
    color: COLORS.text, margin: 0
  });

  // 描述
  slide2.addText(point.desc, {
    x: x + 1.1, y: y + 0.8, w: 3, h: 0.5,
    fontSize: 14, fontFace: "Arial",
    color: COLORS.muted, margin: 0
  });
});

// ============================================
// Slide 3: 解决方案概览
// ============================================
let slide3 = pres.addSlide();
slide3.background = { color: COLORS.dark };

// 标题
slide3.addText("💡 解决方案", {
  x: 0.5, y: 0.4, w: 9, h: 0.7,
  fontSize: 36, fontFace: "Arial", bold: true,
  color: COLORS.lightText, margin: 0
});

// 中心圆
slide3.addShape(pres.shapes.OVAL, {
  x: 4, y: 2.0, w: 2, h: 2,
  fill: { color: COLORS.primary }
});

slide3.addText("知乎\n灵感引擎", {
  x: 4, y: 2.5, w: 2, h: 1,
  fontSize: 14, fontFace: "Arial", bold: true,
  color: COLORS.lightText, align: "center", valign: "middle"
});

// 六个模块环绕
const modules = [
  { name: "💡\n灵感激发", angle: 0 },
  { name: "📋\n结构梳理", angle: 60 },
  { name: "✨\n内容精加工", angle: 120 },
  { name: "🎯\n观点辩证", angle: 180 },
  { name: "📈\n多模态", angle: 240 },
  { name: "🚀\n发布准备", angle: 300 },
];

modules.forEach((mod, i) => {
  const angle = (mod.angle * Math.PI) / 180;
  const cx = 5;
  const cy = 3;
  const r = 2.3;
  const x = cx + r * Math.cos(angle) - 0.6;
  const y = cy + r * Math.sin(angle) - 0.4;

  slide3.addShape(pres.shapes.OVAL, {
    x: x, y: y, w: 1.2, h: 1.2,
    fill: { color: COLORS.secondary }
  });

  slide3.addText(mod.name, {
    x: x, y: y + 0.25, w: 1.2, h: 0.7,
    fontSize: 10, fontFace: "Arial", bold: true,
    color: COLORS.lightText, align: "center", valign: "middle"
  });
});

// ============================================
// Slide 4: 灵感激发
// ============================================
let slide4 = pres.addSlide();
slide4.background = { color: COLORS.light };

// 标题区
slide4.addShape(pres.shapes.RECTANGLE, {
  x: 0, y: 0, w: 10, h: 1.2,
  fill: { color: COLORS.primary }
});

slide4.addText("💡 灵感激发 - 解决不知道写什么", {
  x: 0.5, y: 0.35, w: 9, h: 0.6,
  fontSize: 28, fontFace: "Arial", bold: true,
  color: COLORS.lightText, margin: 0
});

// 功能列表
const inspFeatures = [
  { title: "高流量选题生成", desc: "基于热点分析，生成吸引眼球的主题" },
  { title: "创作角度分析", desc: "分析目标读者，找到最佳切入角度" },
  { title: "热点趋势追踪", desc: "结合时事热点，借势获取流量" },
];

inspFeatures.forEach((f, i) => {
  const y = 1.6 + i * 1.2;

  // 序号圆
  slide4.addShape(pres.shapes.OVAL, {
    x: 0.5, y: y, w: 0.5, h: 0.5,
    fill: { color: COLORS.secondary }
  });

  slide4.addText(String(i + 1), {
    x: 0.5, y: y, w: 0.5, h: 0.5,
    fontSize: 18, fontFace: "Arial", bold: true,
    color: COLORS.lightText, align: "center", valign: "middle"
  });

  slide4.addText(f.title, {
    x: 1.2, y: y - 0.05, w: 4, h: 0.4,
    fontSize: 18, fontFace: "Arial", bold: true,
    color: COLORS.text, margin: 0
  });

  slide4.addText(f.desc, {
    x: 1.2, y: y + 0.4, w: 4, h: 0.4,
    fontSize: 14, fontFace: "Arial",
    color: COLORS.muted, margin: 0
  });
});

// 示例框
slide4.addShape(pres.shapes.RECTANGLE, {
  x: 5.5, y: 1.6, w: 4, h: 3.5,
  fill: { color: "FFFFFF" },
  shadow: { type: "outer", color: "000000", blur: 6, offset: 2, angle: 135, opacity: 0.1 }
});

slide4.addShape(pres.shapes.RECTANGLE, {
  x: 5.5, y: 1.6, w: 4, h: 0.5,
  fill: { color: COLORS.accent }
});

slide4.addText("📌 示例输出", {
  x: 5.5, y: 1.65, w: 4, h: 0.4,
  fontSize: 14, fontFace: "Arial", bold: true,
  color: COLORS.dark, align: "center"
});

slide4.addText([
  { text: "标题：", options: { bold: true } },
  { text: "\"35岁还没升职？可能是你踩了这3个职场雷区\"", options: { breakLine: true } },
  { text: "\n", options: { breakLine: true } },
  { text: "角度：", options: { bold: true } },
  { text: "从职场老黄牛逆袭的角度切入", options: { breakLine: true } },
  { text: "\n", options: { breakLine: true } },
  { text: "热点：", options: { bold: true } },
  { text: "结合\"35岁职场危机\"话题" }
], {
  x: 5.7, y: 2.3, w: 3.6, h: 2.5,
  fontSize: 12, fontFace: "Arial",
  color: COLORS.text, valign: "top"
});

// ============================================
// Slide 5: 内容精加工
// ============================================
let slide5 = pres.addSlide();
slide5.background = { color: COLORS.light };

// 标题区
slide5.addShape(pres.shapes.RECTANGLE, {
  x: 0, y: 0, w: 10, h: 1.2,
  fill: { color: COLORS.secondary }
});

slide5.addText("✨ 内容精加工 - 消除AI味，让内容更自然", {
  x: 0.5, y: 0.35, w: 9, h: 0.6,
  fontSize: 28, fontFace: "Arial", bold: true,
  color: COLORS.lightText, margin: 0
});

// 三列布局
const polishFeatures = [
  { icon: "🔄", title: "消除AI痕迹", items: ["去除机械表达", "增加口语化", "自然过渡句"] },
  { icon: "📝", title: "语言优化", items: ["优化句式结构", "精准用词", "节奏把控"] },
  { icon: "💬", title: "情感共鸣", items: ["加入真实故事", "读者视角", "引发互动"] },
];

polishFeatures.forEach((f, i) => {
  const x = 0.5 + i * 3.1;

  // 卡片
  slide5.addShape(pres.shapes.RECTANGLE, {
    x: x, y: 1.6, w: 2.9, h: 3.5,
    fill: { color: "FFFFFF" },
    shadow: { type: "outer", color: "000000", blur: 6, offset: 2, angle: 135, opacity: 0.1 }
  });

  // 图标
  slide5.addText(f.icon, {
    x: x, y: 1.8, w: 2.9, h: 0.8,
    fontSize: 40, align: "center"
  });

  // 标题
  slide5.addText(f.title, {
    x: x, y: 2.7, w: 2.9, h: 0.5,
    fontSize: 16, fontFace: "Arial", bold: true,
    color: COLORS.text, align: "center"
  });

  // 列表项
  slide5.addText(f.items.map((item, idx) => ({
    text: item,
    options: { bullet: true, breakLine: idx < f.items.length - 1 }
  })), {
    x: x + 0.3, y: 3.3, w: 2.3, h: 1.6,
    fontSize: 12, fontFace: "Arial",
    color: COLORS.muted, paraSpaceAfter: 6
  });
});

// ============================================
// Slide 6: 观点辩证
// ============================================
let slide6 = pres.addSlide();
slide6.background = { color: COLORS.light };

// 标题区
slide6.addShape(pres.shapes.RECTANGLE, {
  x: 0, y: 0, w: 10, h: 1.2,
  fill: { color: COLORS.primary }
});

slide6.addText("🎯 观点辩证 - 多角度深度分析", {
  x: 0.5, y: 0.35, w: 9, h: 0.6,
  fontSize: 28, fontFace: "Arial", bold: true,
  color: COLORS.lightText, margin: 0
});

// 左侧 - 正方
slide6.addShape(pres.shapes.RECTANGLE, {
  x: 0.5, y: 1.6, w: 4.3, h: 3.5,
  fill: { color: COLORS.primary }
});

slide6.addText("👍 支持观点", {
  x: 0.5, y: 1.8, w: 4.3, h: 0.5,
  fontSize: 18, fontFace: "Arial", bold: true,
  color: COLORS.lightText, align: "center"
});

slide6.addText([
  { text: "• 提供有力论据支撑", options: { breakLine: true } },
  { text: "• 引用权威数据案例", options: { breakLine: true } },
  { text: "• 分析支持者的立场逻辑" }
], {
  x: 0.8, y: 2.5, w: 3.7, h: 2.2,
  fontSize: 14, fontFace: "Arial",
  color: COLORS.lightText, paraSpaceAfter: 12
});

// 右侧 - 反方
slide6.addShape(pres.shapes.RECTANGLE, {
  x: 5.2, y: 1.6, w: 4.3, h: 3.5,
  fill: { color: COLORS.secondary }
});

slide6.addText("👎 反对观点", {
  x: 5.2, y: 1.8, w: 4.3, h: 0.5,
  fontSize: 18, fontFace: "Arial", bold: true,
  color: COLORS.lightText, align: "center"
});

slide6.addText([
  { text: "• 指出潜在问题风险", options: { breakLine: true } },
  { text: "• 揭示不同角度解读", options: { breakLine: true } },
  { text: "• 展现客观理性分析" }
], {
  x: 5.5, y: 2.5, w: 3.7, h: 2.2,
  fontSize: 14, fontFace: "Arial",
  color: COLORS.lightText, paraSpaceAfter: 12
});

// 底部总结
slide6.addText("→ 帮助创作者形成客观、深度的论述", {
  x: 0.5, y: 5.2, w: 9, h: 0.4,
  fontSize: 14, fontFace: "Arial", italic: true,
  color: COLORS.muted, align: "center"
});

// ============================================
// Slide 7: 技术架构
// ============================================
let slide7 = pres.addSlide();
slide7.background = { color: COLORS.dark };

// 标题
slide7.addText("🏗️ 技术架构", {
  x: 0.5, y: 0.4, w: 9, h: 0.7,
  fontSize: 36, fontFace: "Arial", bold: true,
  color: COLORS.lightText, margin: 0
});

// 技术栈
const techStack = [
  { name: "Python", desc: "核心逻辑" },
  { name: "Gradio", desc: "Web界面" },
  { name: "DeepSeek", desc: "LLM引擎" },
];

techStack.forEach((tech, i) => {
  const x = 0.8 + i * 3.1;

  slide7.addShape(pres.shapes.RECTANGLE, {
    x: x, y: 1.4, w: 2.7, h: 1.2,
    fill: { color: COLORS.primary }
  });

  slide7.addText(tech.name, {
    x: x, y: 1.5, w: 2.7, h: 0.6,
    fontSize: 18, fontFace: "Arial", bold: true,
    color: COLORS.lightText, align: "center"
  });

  slide7.addText(tech.desc, {
    x: x, y: 2.1, w: 2.7, h: 0.4,
    fontSize: 12, fontFace: "Arial",
    color: COLORS.accent, align: "center"
  });
});

// 架构特点
const features = [
  "🧩 模块化设计 - 每个功能独立Stage",
  "🔄 Pipeline模式 - 支持完整流程一键生成",
  "📊 上下文传递 - 各阶段数据无缝衔接",
  "⚡ 异步执行 - Web界面不卡顿",
  "📚 知识库增强 - 接入灵感挖掘知识",
];

slide7.addText(features.map((f, i) => ({
  text: f,
  options: { breakLine: i < features.length - 1 }
})), {
  x: 0.8, y: 2.9, w: 8.4, h: 2.4,
  fontSize: 16, fontFace: "Arial",
  color: COLORS.lightText, paraSpaceAfter: 10
});

// ============================================
// Slide 8: 使用方式
// ============================================
let slide8 = pres.addSlide();
slide8.background = { color: COLORS.light };

// 标题
slide8.addText("🚀 使用方式", {
  x: 0.5, y: 0.4, w: 9, h: 0.7,
  fontSize: 36, fontFace: "Arial", bold: true,
  color: COLORS.primary, margin: 0
});

// 方式一：Web界面
slide8.addShape(pres.shapes.RECTANGLE, {
  x: 0.5, y: 1.3, w: 4.3, h: 2.0,
  fill: { color: COLORS.primary }
});

slide8.addText("🌐 Web界面（推荐）", {
  x: 0.5, y: 1.5, w: 4.3, h: 0.5,
  fontSize: 18, fontFace: "Arial", bold: true,
  color: COLORS.lightText, align: "center"
});

slide8.addText("python web_app_v2.py\n访问 http://localhost:7861", {
  x: 0.7, y: 2.1, w: 3.9, h: 1.0,
  fontSize: 14, fontFace: "Consolas",
  color: COLORS.lightText
});

// 方式二：命令行
slide8.addShape(pres.shapes.RECTANGLE, {
  x: 5.2, y: 1.3, w: 4.3, h: 2.0,
  fill: { color: COLORS.secondary }
});

slide8.addText("⌨️ 命令行模式", {
  x: 5.2, y: 1.5, w: 4.3, h: 0.5,
  fontSize: 18, fontFace: "Arial", bold: true,
  color: COLORS.lightText, align: "center"
});

slide8.addText("python main.py -m full -t \"主题\"", {
  x: 5.4, y: 2.1, w: 3.9, h: 1.0,
  fontSize: 14, fontFace: "Consolas",
  color: COLORS.lightText
});

// 命令行参数说明
slide8.addText("命令行参数说明：", {
  x: 0.5, y: 3.6, w: 9, h: 0.4,
  fontSize: 16, fontFace: "Arial", bold: true,
  color: COLORS.text
});

const cmdParams = [
  "-t, --topic    创作主题（必填）",
  "--type         内容类型：回答/文章/想法",
  "-m, --module   运行模块：full/inspiration/outline/polish/debate/visual/publish",
];

slide8.addText(cmdParams.map((p, i) => ({
  text: p,
  options: { breakLine: i < cmdParams.length - 1 }
})), {
  x: 0.5, y: 4.1, w: 9, h: 1.2,
  fontSize: 13, fontFace: "Consolas",
  color: COLORS.muted, paraSpaceAfter: 6
});

// ============================================
// Slide 9: 效率对比
// ============================================
let slide9 = pres.addSlide();
slide9.background = { color: COLORS.light };

// 标题
slide9.addText("📊 使用效果对比", {
  x: 0.5, y: 0.4, w: 9, h: 0.7,
  fontSize: 36, fontFace: "Arial", bold: true,
  color: COLORS.primary, margin: 0
});

// 对比表格
const tableData = [
  [
    { text: "指标", options: { bold: true, fill: { color: COLORS.primary }, color: COLORS.lightText } },
    { text: "传统方式", options: { bold: true, fill: { color: COLORS.primary }, color: COLORS.lightText } },
    { text: "使用Agent", options: { bold: true, fill: { color: COLORS.primary }, color: COLORS.lightText } },
  ],
  ["选题时间", "30分钟+", "3分钟 ⚡"],
  ["内容结构", "随意", "专业框架"],
  ["AI味道", "明显", "自然流畅"],
  ["多角度分析", "单一", "辩证全面"],
  ["配图制作", "需要额外工具", "自动生成"],
];

slide9.addTable(tableData, {
  x: 1, y: 1.3, w: 8, h: 3.5,
  colW: [2.5, 2.75, 2.75],
  fontSize: 14, fontFace: "Arial",
  color: COLORS.text,
  border: { pt: 0.5, color: "E2E8F0" },
  align: "center", valign: "middle"
});

// 结论
slide9.addShape(pres.shapes.RECTANGLE, {
  x: 2, y: 5.0, w: 6, h: 0.5,
  fill: { color: COLORS.accent }
});

slide9.addText("效率提升 10倍+，内容质量更有保障！", {
  x: 2, y: 5.05, w: 6, h: 0.4,
  fontSize: 16, fontFace: "Arial", bold: true,
  color: COLORS.dark, align: "center"
});

// ============================================
// Slide 10: 结束页
// ============================================
let slide10 = pres.addSlide();
slide10.background = { color: COLORS.dark };

// 装饰
slide10.addShape(pres.shapes.OVAL, {
  x: -2, y: -2, w: 5, h: 5,
  fill: { color: COLORS.primary, transparency: 60 }
});

slide10.addShape(pres.shapes.OVAL, {
  x: 7, y: 3, w: 5, h: 5,
  fill: { color: COLORS.secondary, transparency: 50 }
});

// 主标题
slide10.addText("谢谢大家！", {
  x: 0.5, y: 1.8, w: 9, h: 1,
  fontSize: 48, fontFace: "Arial", bold: true,
  color: COLORS.lightText, align: "center"
});

// 副标题
slide10.addText("欢迎交流探讨 🙌", {
  x: 0.5, y: 3.0, w: 9, h: 0.6,
  fontSize: 24, fontFace: "Arial",
  color: COLORS.accent, align: "center"
});

// 分隔线
slide10.addShape(pres.shapes.RECTANGLE, {
  x: 3.5, y: 3.8, w: 3, h: 0.03,
  fill: { color: COLORS.accent }
});

// 底部信息
slide10.addText("知乎灵感引擎 - 让AI成为你的创作助手", {
  x: 0.5, y: 4.2, w: 9, h: 0.4,
  fontSize: 14, fontFace: "Arial",
  color: COLORS.muted, align: "center"
});

// 保存文件
pres.writeFile({ fileName: "知乎灵感引擎分享.pptx" })
  .then(() => {
    console.log("✅ PPT已生成: 知乎灵感引擎分享.pptx");
  })
  .catch(err => {
    console.error("❌ 生成失败:", err);
  });
