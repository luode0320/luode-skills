<script setup lang="ts">
/* 菜单：纵向或横向的导航列表，支持子菜单递归展开与折叠态。
   选中态走蓝色浅底 + 蓝色字；展开态与选中态各自独立，互不覆盖。 */
import { computed } from 'vue'
import Icon from '@/components/Icon.vue'
import MenuNode from '@/components/extend/MenuNode.vue'

export interface MenuItem {
  key: string
  label: string
  icon?: string
  disabled?: boolean
  /** 分组标题：连续同组的菜单项只在组首渲染一次小标题，不占选中位也不可点 */
  group?: string
  children?: MenuItem[]
}

const props = withDefaults(defineProps<{
  items: MenuItem[]
  modelValue?: string
  collapsed?: boolean
  mode?: 'vertical' | 'horizontal'
  /** 无菜单项时的文案：权限过滤后可能整棵为空，空 ul 对读屏是一段无内容区域 */
  emptyText?: string
}>(), {
  mode: 'vertical',
  emptyText: '暂无菜单',
})

const emit = defineEmits<{ (e: 'update:modelValue', key: string): void }>()

/** [参数] key 被选中的菜单项 [返回] 无；选中项上抛给调用方接管 */
function select(key: string) {
  emit('update:modelValue', key)
}

/**
 * [参数] item 当前菜单项、index 其在同级列表中的位置
 * [返回] 需要渲染的分组标题；同组后续项与无分组项一律返回空串
 * 折叠态只留图标，标题没有落点，一并返回空串，避免窄栏被文字撑开
 */
function groupTitleOf(item: MenuItem, index: number): string {
  if (props.collapsed) return ''
  const group = item.group?.trim()
  if (!group) return ''
  return props.items[index - 1]?.group?.trim() === group ? '' : group
}

/** [参数] 无 [返回] 当前菜单为纵向模式 */
const isVertical = computed(() => props.mode === 'vertical')
</script>

<template>
  <p v-if="!items.length" :class="['x-menu-empty', `is-${mode}`]">{{ emptyText }}</p>
  <ul
    v-else
    :class="['x-menu', `is-${mode}`, collapsed && 'is-collapsed']"
    role="menu"
    :aria-orientation="isVertical ? 'vertical' : 'horizontal'"
  >
    <template v-for="(item, index) in items" :key="item.key">
      <li v-if="groupTitleOf(item, index)" class="x-menu-group" role="presentation">{{ groupTitleOf(item, index) }}</li>
      <MenuNode
        :item="item"
        :depth="0"
        :vertical="isVertical"
        :collapsed="collapsed"
        :selected="modelValue"
        @select="select"
      />
    </template>
  </ul>
</template>

<style scoped>
.x-menu {
  display: flex;
  gap: 2px;
  margin: 0;
  padding: 0;
  list-style: none;
}
.x-menu.is-vertical { flex-direction: column; }
.x-menu.is-horizontal { flex-direction: row; align-items: center; }
/* 空态不做居中：菜单本身是左对齐列表，居中会与有项时的视觉基线错位 */
.x-menu-empty {
  margin: 0;
  padding: 14px 10px;
  font-size: var(--fs-body);
  color: var(--ink-faint);
}
.x-menu-empty.is-horizontal { padding: 0 10px; }
/* 分组标题：比菜单项更矮更轻，且不接收指针事件，避免看起来像一条可点项；
   横向菜单里标题与项同排，靠右侧细线与项分隔，纵向时只做上下留白 */
.x-menu-group {
  padding: 10px 10px 4px;
  font-size: var(--fs-caption);
  font-weight: 600;
  letter-spacing: .02em;
  color: var(--ink-faint);
  user-select: none;
  pointer-events: none;
}
.x-menu.is-horizontal > .x-menu-group {
  padding: 0 6px;
  border-right: 1px solid var(--line);
  margin-right: 4px;
}
.x-menu.is-horizontal > .x-menu-group:first-child { padding-left: 10px; }
</style>
