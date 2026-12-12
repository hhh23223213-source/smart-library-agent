<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts/core'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([
    BarChart,
    LineChart,
    PieChart,
    GridComponent,
    TooltipComponent,
    LegendComponent,
    CanvasRenderer,
])

/**
 * ECharts 封装：按设计令牌出图（单色相、淡网格、无多余 chrome）。
 * 副作用全部可清理：resize 监听与实例在卸载时销毁。
 */
const props = defineProps({
    option: { type: Object, required: true },
    height: { type: Number, default: 220 },
})

const el = ref(null)
let chart = null
let ro = null

const BASE = {
    color: ['#2563eb', '#94a3b8', '#60a5fa'],
    textStyle: { fontFamily: 'DM Sans, PingFang SC, Microsoft YaHei, sans-serif' },
    grid: { left: 8, right: 12, top: 24, bottom: 4, containLabel: true },
    tooltip: {
        trigger: 'axis',
        borderColor: '#e3e8f0',
        borderWidth: 1,
        padding: [6, 10],
        textStyle: { fontSize: 12, color: '#0f172a' },
        axisPointer: { lineStyle: { color: '#cbd5e1' } },
    },
}

function render() {
    if (!chart || !props.option) return
    chart.setOption({ ...BASE, ...props.option }, true)
}

onMounted(() => {
    chart = echarts.init(el.value)
    render()
    ro = new ResizeObserver(() => chart?.resize())
    ro.observe(el.value)
})

watch(() => props.option, render, { deep: true })

onBeforeUnmount(() => {
    ro?.disconnect()
    chart?.dispose()
    chart = null
})
</script>

<template>
    <div ref="el" :style="{ width: '100%', height: height + 'px' }" />
</template>
