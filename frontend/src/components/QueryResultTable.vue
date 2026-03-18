<script setup lang="ts">
import type { QueryTable } from '@/types'

defineProps<{ table: QueryTable }>()

function levelStyle(value: string | number | null): string {
  if (typeof value !== 'string') return ''
  switch (value.toUpperCase()) {
    case 'CRITICAL': return 'color: #f87171; background: rgba(239,68,68,0.1); border: 1px solid rgba(239,68,68,0.2); border-radius: 4px; padding: 1px 6px; font-weight: 600; font-size: 10px; letter-spacing: 0.05em;'
    case 'ERROR':    return 'color: #fb923c; background: rgba(249,115,22,0.1); border: 1px solid rgba(249,115,22,0.2); border-radius: 4px; padding: 1px 6px; font-weight: 600; font-size: 10px; letter-spacing: 0.05em;'
    case 'WARN':     return 'color: #fbbf24; background: rgba(245,158,11,0.1); border: 1px solid rgba(245,158,11,0.2); border-radius: 4px; padding: 1px 6px; font-weight: 600; font-size: 10px; letter-spacing: 0.05em;'
    case 'INFO':     return 'color: #60a5fa; background: rgba(59,130,246,0.1); border: 1px solid rgba(59,130,246,0.2); border-radius: 4px; padding: 1px 6px; font-weight: 600; font-size: 10px; letter-spacing: 0.05em;'
    case 'DEBUG':    return 'color: #94a3b8; background: rgba(148,163,184,0.08); border: 1px solid rgba(148,163,184,0.15); border-radius: 4px; padding: 1px 6px; font-weight: 600; font-size: 10px; letter-spacing: 0.05em;'
    default:         return ''
  }
}

const LOG_LEVEL_COL = 'log_level'
</script>

<template>
  <div class="mt-3 w-full max-w-[85vw]">
    <div class="rounded-xl overflow-hidden" style="border: 1px solid #1a2540;">
      <div class="max-h-72 overflow-y-auto overflow-x-auto">
        <table class="min-w-full text-xs border-collapse">
          <thead>
            <tr style="background: rgba(17,30,51,0.95);">
              <th
                v-for="col in table.columns"
                :key="col"
                class="sticky top-0 z-10 px-3 py-2.5 text-left font-semibold whitespace-nowrap uppercase tracking-wider"
                style="color: #475569; background: rgba(12,21,37,0.98); border-bottom: 1px solid #1a2540; font-size: 10px;"
              >
                {{ col }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(row, rowIdx) in table.rows"
              :key="rowIdx"
              class="transition-colors duration-75"
              :style="rowIdx % 2 === 0 ? 'background: rgba(17,30,51,0.4)' : 'background: rgba(12,21,37,0.3)'"
              @mouseenter="($event.currentTarget as HTMLElement).style.background = 'rgba(59,130,246,0.05)'"
              @mouseleave="($event.currentTarget as HTMLElement).style.background = rowIdx % 2 === 0 ? 'rgba(17,30,51,0.4)' : 'rgba(12,21,37,0.3)'"
            >
              <td
                v-for="(cell, cellIdx) in row"
                :key="cellIdx"
                class="px-3 py-2 whitespace-nowrap"
                style="color: #94a3b8; border-bottom: 1px solid rgba(26,37,64,0.5);"
              >
                <span
                  v-if="table.columns[cellIdx] === LOG_LEVEL_COL && cell !== null"
                  :style="levelStyle(cell)"
                >{{ cell }}</span>
                <span v-else>{{ cell !== null ? cell : '—' }}</span>
              </td>
            </tr>
            <tr v-if="table.rows.length === 0">
              <td
                :colspan="table.columns.length"
                class="px-3 py-4 text-center italic"
                style="color: #334155;"
              >
                No rows returned
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <p class="mt-1.5 text-right text-[10px]" style="color: #334155;">
      {{ table.row_count }} row{{ table.row_count === 1 ? '' : 's' }} returned
    </p>
  </div>
</template>
