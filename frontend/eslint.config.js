/**
 * ESLint 扁平配置（ESLint 9）。
 *
 * 定级口径：**当前已清零的规则 → error（真门禁）**，**存量债务 → warn（棘轮）**。
 * `npm run lint` 用 `--max-warnings` 卡在基线值上：新增告警会红，修掉之后把基线调低，
 * 只降不升（基线数值见 package.json 的 lint 脚本，改动时一并改注释）。
 *
 * 为什么不一上来全 error：本仓前端 60k 行、445 处 `any`，一次性清零的改动量会把
 * 版本提交淹没；棘轮能让「不再变坏」先落地，再逐版收口。
 *
 * 与 Prettier 的分工：Prettier 只管格式（不进门禁，存量 124 个 .vue 未格式化过），
 * 本文件用 eslint-config-prettier 关掉与格式冲突的规则，避免两边打架。
 */
import js from '@eslint/js'
import globals from 'globals'
import pluginVue from 'eslint-plugin-vue'
import tseslint from 'typescript-eslint'
import prettier from 'eslint-config-prettier'

export default tseslint.config(
  {
    ignores: [
      'dist/**',
      'node_modules/**',
      'html/**',
      // 构建期生成的类型声明（unplugin-auto-import 产出），不手改
      'auto-imports.d.ts',
      'src/types/**/*.d.ts'
    ]
  },

  js.configs.recommended,
  ...tseslint.configs.recommended,

  // .vue 走 vue-eslint-parser，`<script lang="ts">` 内再交给 TS 解析器
  ...pluginVue.configs['flat/essential'],
  {
    files: ['**/*.vue'],
    languageOptions: {
      parserOptions: { parser: tseslint.parser }
    }
  },

  {
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'module',
      globals: { ...globals.browser, ...globals.node }
    },
    rules: {
      // ── 已有债务：先 warn，逐版收口 ────────────────────────────────────
      // 632 处显式 any 是历史类型债务（CI 不做类型门禁时的产物），
      // 新写的代码不再新增即可；清零后提到 error。
      '@typescript-eslint/no-explicit-any': 'warn',
      // 未使用变量/空块在存量模板里较多，且常是「预留但未启用」的占位
      'no-empty': 'warn',
      'prefer-const': 'warn',
      // 若依脚手架组件（Crontab / FileUpload / ImageUpload / Pagination 等）里的存量问题：
      // props 默认值非工厂函数、未声明 emits、prop 与局部 ref 同名、直接改 props。
      // 都是真问题，但修它们要动脚手架组件的运行时行为，留到专项再收口——先靠棘轮挡住新增。
      'vue/require-valid-default-prop': 'warn',
      'vue/valid-define-emits': 'warn',
      'vue/no-dupe-keys': 'warn',
      'vue/no-mutating-props': 'warn',
      'vue/no-deprecated-slot-attribute': 'warn',
      // 以下为 JS/TS 侧存量：正则里多余的转义、`label:`、`hasOwnProperty` 直接调用等
      'no-useless-escape': 'warn',
      'no-unused-labels': 'warn',
      'no-var': 'warn',
      'no-prototype-builtins': 'warn',
      '@typescript-eslint/ban-ts-comment': 'warn',
      '@typescript-eslint/no-unused-expressions': 'warn',

      // ── 与 Vue 3 / 若依脚手架约定冲突，显式关掉 ────────────────────────
      // 页面组件按目录约定命名（index.vue / items.vue），单文件组件名不强制多词
      'vue/multi-word-component-names': 'off',
      // TS 已接管未定义检查与未使用检查，JS 版规则会与类型断言打架
      'no-undef': 'off',
      'no-unused-vars': 'off',
      '@typescript-eslint/no-unused-vars': 'off',
      // 若依脚手架大量使用 `require`/CommonJS 兼容写法（vite 配置侧）
      '@typescript-eslint/no-require-imports': 'off'
    }
  },

  // 构建脚本与 Node 侧配置按 Node 环境解析
  {
    files: ['vite/**/*.ts', 'vite.config.ts', 'eslint.config.js'],
    languageOptions: { globals: { ...globals.node } }
  },

  prettier
)
