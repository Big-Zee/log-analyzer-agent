<script setup lang="ts">
import type { QueryTable } from '@/types'

defineProps<{ table: QueryTable }>()
</script>

<template>
  <div class="mt-2 w-full max-w-[80vw]">
    <div class="overflow-x-auto rounded-lg border border-gray-200 shadow-sm">
      <div class="max-h-72 overflow-y-auto">
        <table class="min-w-full text-xs border-collapse">
          <thead>
            <tr>
              <th
                v-for="col in table.columns"
                :key="col"
                class="sticky top-0 z-10 bg-gray-100 px-3 py-2 text-left font-semibold text-gray-700 border-b border-gray-200 whitespace-nowrap"
              >
                {{ col }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(row, rowIdx) in table.rows"
              :key="rowIdx"
              class="even:bg-gray-50"
            >
              <td
                v-for="(cell, cellIdx) in row"
                :key="cellIdx"
                class="px-3 py-1.5 text-gray-800 border-b border-gray-100 whitespace-nowrap"
              >
                {{ cell !== null ? cell : '—' }}
              </td>
            </tr>
            <tr v-if="table.rows.length === 0">
              <td
                :colspan="table.columns.length"
                class="px-3 py-3 text-center text-gray-400 italic"
              >
                No rows returned
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <p class="mt-1 text-right text-xs text-gray-400">{{ table.row_count }} row(s) returned</p>
  </div>
</template>
