/**
 * 列表页排序（时间列 / 人员列）的统一入口。
 *
 * 约定：
 *   - 可排序列写 `sortable="custom"`，列 `prop` 必须与后端排序白名单键一致；
 *   - 表格绑定 `ref="tableRef"` 与 `@sort-change="handleSortChange"`；
 *   - 重置时调用 `resetSort()`，同时清掉查询参数与表头箭头，再回到默认顺序。
 * 后端只接受白名单列；人员列按姓名拼音排序，新增列表须同时登记白名单。
 */
import { isRef, ref, type Ref } from 'vue'

export type MousseSortOrder = 'ascending' | 'descending' | null

export interface MousseSortChange {
  prop?: string | null
  order?: MousseSortOrder
}

export interface SortableQuery {
  orderByColumn?: string
  isAsc?: string
}

type SortTableExposed = {
  clearSort?: () => void
  toggleRowSelection?: (row: unknown, selected?: boolean) => void
}

export function useMousseTableSort(
  params: SortableQuery | Ref<SortableQuery>,
  reload: () => void
) {
  const tableRef = ref<SortTableExposed>()
  let clearing = false
  const current = (): SortableQuery => (isRef(params) ? params.value : params)

  function writeSort(prop?: string | null, order?: MousseSortOrder): void {
    const query = current()
    if (prop && order) {
      query.orderByColumn = prop
      query.isAsc = order === 'ascending' ? 'asc' : 'desc'
    } else {
      delete query.orderByColumn
      delete query.isAsc
    }
  }

  function handleSortChange({ prop, order }: MousseSortChange): void {
    if (clearing) return
    writeSort(prop, order ?? null)
    reload()
  }

  /** 重置排序：清查询参数并收起表头箭头；调用方随后自行刷新列表。 */
  function resetSort(): void {
    writeSort(null, null)
    clearing = true
    tableRef.value?.clearSort?.()
    queueMicrotask(() => {
      clearing = false
    })
  }

  return { tableRef, handleSortChange, resetSort }
}
