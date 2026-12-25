#!/usr/bin/env node
/**
 * 类型门禁（棘轮）——`vue-tsc --noEmit` 的错误数只降不升。
 *
 * 为什么不是直接让 CI 跑 `vue-tsc --noEmit`：本仓前端从未做过类型门禁，
 * 首次全量检查有 215 条既有错误（`any` 解引用、`ComponentInternalInstance | null`
 * 未收窄等），一次清零会做成一个几千行的巨型提交，反而看不清版本改了什么。
 * 这里把「当前错误数」记进 `typecheck-baseline.json`：新增错误立刻红，修掉的错误
 * 顺手把基线调低即可，方向永远是收敛。
 *
 * 与 ESLint 的分工：ESLint 管写法（规则级），vue-tsc 管类型（语义级）——
 * `@typescript-eslint/no-explicit-any` 只是 warn，真正拦住的是这里。
 *
 * 用法（在 ruoyi-ui 下）：
 *   npm run typecheck            # 校验：超过基线即 exit 1
 *   npm run typecheck -- --update  # 修完债之后把基线降到当前值（只应调低）
 *
 * 退出码：0 通过 / 1 超过基线 / 2 环境缺失（node_modules 没装）。
 */
import { spawnSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const UI = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const BASELINE = path.join(UI, 'typecheck-baseline.json')
const BIN = path.join(UI, 'node_modules', 'vue-tsc', 'bin', 'vue-tsc.js')

if (!fs.existsSync(BIN)) {
  console.error('[typecheck] 没找到 vue-tsc，先执行 npm ci（或 npm i）')
  process.exit(2)
}

// 只认「文件(行,列): error TSxxxx」开头的行——续行（以空白开头）是错误说明，不重复计数
const ERROR_LINE = /^\S.*\(\d+,\d+\): error TS\d+/

const run = spawnSync(process.execPath, [BIN, '--noEmit', '--pretty', 'false'], {
  cwd: UI,
  encoding: 'utf8',
  maxBuffer: 64 * 1024 * 1024
})

if (run.error) {
  console.error('[typecheck] 执行 vue-tsc 失败：' + run.error.message)
  process.exit(2)
}

const output = (run.stdout || '') + (run.stderr || '')
const errors = output.split(/\r?\n/).filter((line) => ERROR_LINE.test(line))

const baseline = fs.existsSync(BASELINE)
  ? JSON.parse(fs.readFileSync(BASELINE, 'utf8'))
  : null

const update = process.argv.includes('--update')

if (update || !baseline) {
  const next = {
    errors: errors.length,
    note: 'vue-tsc 既有类型错误数（棘轮：只允许调低，禁止为了过门禁调高）',
    updated: new Date().toISOString().slice(0, 10)
  }
  fs.writeFileSync(BASELINE, JSON.stringify(next, null, 2) + '\n', 'utf8')
  console.log(`[typecheck] 基线已更新为 ${errors.length} 条`)
  process.exit(0)
}

if (errors.length > baseline.errors) {
  const byFile = new Map()
  for (const line of errors) {
    const file = line.split('(')[0]
    byFile.set(file, (byFile.get(file) || 0) + 1)
  }
  console.error(
    `[typecheck] ✗ 类型错误 ${errors.length} 条，超过基线 ${baseline.errors} 条（新增 ${errors.length - baseline.errors}）`
  )
  console.error('[typecheck] 出错文件（错误数）：')
  for (const [file, n] of [...byFile].sort((a, b) => b[1] - a[1]).slice(0, 20)) {
    console.error(`  ${n.toString().padStart(3)}  ${file}`)
  }
  console.error('[typecheck] 完整输出：node node_modules/vue-tsc/bin/vue-tsc.js --noEmit')
  process.exit(1)
}

const delta = baseline.errors - errors.length
console.log(
  `[typecheck] ✓ 类型错误 ${errors.length} 条，基线 ${baseline.errors} 条` +
    (delta > 0 ? `（已修复 ${delta} 条，可把基线调低）` : '')
)
