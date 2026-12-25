#!/usr/bin/env node
/**
 * .vue 模板结构静态点检（慕斯）。
 * 1. 使用 frontend/node_modules 里 Vue 官方 compiler-sfc 编译模板，提前发现缺结束标签等构建期错误；
 * 2. 禁止模板内部出现无结构指令的裸 <template>（会被当字面 <template> 元素而整段 display:none）；
 * 3. 检查模板中 HTML 注释成对闭合，防止提前闭合把注释文字渲染到页面。
 * 用法：node e2e/vue_sfc_check.cjs [file.vue ...] | --self-test
 */
const fs = require('fs')
const path = require('path')
const { createRequire } = require('module')

const ROOT = path.resolve(__dirname, '..')
const FE = path.join(ROOT, 'frontend')
const SRC = path.join(FE, 'src')

function loadCompiler() {
  try {
    const req = createRequire(path.join(FE, 'package.json'))
    return req('vue/compiler-sfc')
  } catch (error) {
    console.error('缺少 frontend/node_modules 的 vue/compiler-sfc，请先在 frontend 执行 npm ci：' + error.message)
    process.exit(2)
  }
}

function checkTemplate(content, filename, compiler) {
  const errors = []
  const result = compiler.compileTemplate({ source: content, filename, id: 'mousse-check' })
  for (const err of result.errors || []) errors.push('模板编译：' + (err.message || String(err)))
  // 裸 <template>：没有任何属性，或属性里没有结构指令/v-slot 简写。
  const tagRe = /<template(\s[^>]*)?>/g
  let match
  while ((match = tagRe.exec(content))) {
    const attrs = (match[1] || '').trim()
    if (!attrs || !/(^|\s)(v-if|v-else|v-else-if|v-for|v-slot|#)/.test(attrs)) {
      errors.push('裸 <template>（无结构指令，会被当作不可见字面元素）')
    }
  }
  // 注释配对：<!-- 与 --> 必须按序成对。
  const commentRe = /<!--|-->/g
  let depth = 0
  while ((match = commentRe.exec(content))) {
    if (match[0] === '<!--') depth += 1
    else {
      if (depth === 0) { errors.push('出现没有 <!-- 配对的孤儿 -->'); break }
      depth -= 1
    }
  }
  if (depth > 0) errors.push('存在未闭合的 HTML 注释 <!--')
  return [...new Set(errors)]
}

function selfTest(compiler) {
  const broken = '<template>\n  <div><el-tabs><el-tab-pane name="a"><div>x</div></el-tab-pane></el-tabs></div>\n</template>\n'
  const parsed = compiler.parse(broken, { filename: 'broken.vue' })
  const errs = checkTemplate(parsed.descriptor.template.content, 'broken.vue', compiler)
  if (!errs.some(e => e.startsWith('模板编译'))) { console.error('自检失败：缺结束标签未报错'); return 1 }
  const bare = checkTemplate('<div><template><span>x</span></template></div>', 'bare.vue', compiler)
  if (!bare.some(e => e.includes('裸 <template>'))) { console.error('自检失败：裸 template 未报错'); return 1 }
  const comment = checkTemplate('<div>x</div><!-- a --> still <!-- b --> ok', 'comment.vue', compiler)
  if (!comment.length) { console.error('自检失败：注释异常未报错'); return 1 }
  const good = checkTemplate('<div><template v-if="ok"><span>x</span></template></div>', 'good.vue', compiler)
  if (good.length) { console.error('自检失败：合法模板误报：' + good.join('; ')); return 1 }
  console.log('Vue SFC 结构点检自测通过')
  return 0
}

function main() {
  const compiler = loadCompiler()
  const args = process.argv.slice(2)
  if (args.includes('--self-test')) process.exit(selfTest(compiler))
  let files = args.filter(a => !a.startsWith('--'))
  if (!files.length) {
    const walk = dir => fs.readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
      const full = path.join(dir, entry.name)
      return entry.isDirectory() ? walk(full) : (entry.name.endsWith('.vue') ? [full] : [])
    })
    files = walk(SRC)
  }
  let failed = 0
  for (const file of files) {
    const abs = path.resolve(file)
    const source = fs.readFileSync(abs, 'utf8')
    const { descriptor, errors } = compiler.parse(source, { filename: abs })
    const problems = errors.map(e => 'SFC 解析：' + (e.message || String(e)))
    if (descriptor && descriptor.template) problems.push(...checkTemplate(descriptor.template.content, abs, compiler))
    if (problems.length) {
      failed += 1
      console.error(path.relative(ROOT, abs))
      for (const p of [...new Set(problems)]) console.error('  - ' + p)
    }
  }
  if (failed) { console.error(`Vue SFC 结构点检失败：${failed}/${files.length} 个文件`); process.exit(1) }
  console.log(`Vue SFC 结构点检通过：${files.length} 个文件`)
}

main()
