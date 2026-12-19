/* 数据输入类策展变体：机械派生只能覆盖 enum/boolean/number 三类契约，
   值域不同 / 受控状态切换 / 插槽内容变化等语义维度需人工补齐，
   与 base、generated 归并后每类组件恰好 ≥3 组可用示例。
   最近修改时间：2026-10-17 11:07:00；改动原因：日期时间族迁出到 curated-datetime，
   本文件补空值占位与多值状态等真实可见差异，并合并重复的对象字面量键。 */
import { h } from 'vue'
import { required } from '../../utils/validate'
import Radio from '../../components/extend/Radio.vue'
import StatusTag from '../../components/ui/StatusTag.vue'
import SelectComp from '../../components/ui/Select.vue'
import TextInput from '../../components/ui/TextInput.vue'
import type { VariantShape } from './demo-variants.types'

/** 输入类组件的策展变体：标签写明差异点，值必须与基础示例不同，否则守卫判为伪变体 */
export const CURATED_INPUTS: Record<string, VariantShape[]> = {
  ColorPicker: [
    /* presets 只在打开面板后渲染，modelValue='' 会被组件回落到同一个默认色，
       两种写法在任何状态下都与基础格看不出差别，故改为收起态就可见的 showText 差异 */
    { label: '自定义色板', props: { presets: ['#236de9', '#3f9d54', '#d97b2b', '#c0392b'] } },
    { label: '不显示色值', props: { showText: false } },
  ],
  CheckboxGroup: [
    { label: '未勾选', props: { modelValue: [] } },
    { label: '只勾 B', props: { modelValue: ['b'] } },
    { label: '勾满三项', props: { modelValue: ['a', 'b', 'c'] } },
  ],
  CollapseItem: [
    { label: '禁用项', props: { name: 'x', title: '禁用面板', disabled: true } },
    { label: '长标题', props: { name: 'y', title: '权限变更审计与回滚记录' } },
    { label: '带正文', props: { name: 'z', title: '展开后可见正文' }, slots: { default: () => h('p', {}, '折叠项正文内容。') } },
  ],
  Field: [
    { label: '错误态', props: { error: '请输入姓名' } },
    { label: '通栏跨度', props: { wide: true, span: true } },
    { label: '分组容器', props: { group: true } },
  ],
  InputGroup: [
    /* 契约只有 direction 一项且基础已横排：竖排改走插槽差异，两行独立输入框 */
    {
      label: '竖排两栏',
      props: { direction: 'vertical' },
      slots: {
        default: () => [
          h(TextInput, { modelValue: '总部', placeholder: '部门' }),
          h(TextInput, { modelValue: '罗德', placeholder: '负责人' }),
        ],
      },
    },
    { label: '插槽内容差异', slots: { default: () => [h(TextInput, { modelValue: '研发部', placeholder: '子部门' })] } },
  ],
  Form: [
    /* 基础示例：两字段必填校验，竖排。这里给「填全可提交」与「只填一项」两种真实可用态，
       再加上派生已覆盖的行内布局 */
    {
      label: '已填全可提交',
      props: { model: { name: '罗德', phone: '13800000001' } },
    },
    {
      label: '只填姓名',
      props: { model: { name: '罗德', phone: '' } },
    },
    /* 控件档位只重设本表内的 --control-h，与页面其他区域无关，并排可见 30px 与 36px 的高差 */
    { label: '紧凑档位', props: { size: 'sm' } },
    { label: '宽松档位', props: { size: 'lg' } },
    /* 字段联动：角色变化时重校验依赖它的字段；必须带上 rules，否则联动规则表为空看不出差异 */
    {
      label: '字段联动',
      props: {
        model: { role: 'admin', dept: '' },
        rules: {
          role: [required('请选择角色')],
          dept: [required('请选择部门')],
        },
        linkage: { role: ['dept'] },
      },
    },
  ],
  /* 文本/搜索类：基础格都已 clearable，机械派生覆盖 disabled / clearable，
     这里补空值占位与另一组候选，让输入框在收起态也能看出差别 */
  AutoComplete: [
    { label: '空值占位', props: { modelValue: '', placeholder: '输入姓名首字' } },
    { label: '已选林可', props: { modelValue: '林可' } },
    /* 候选被权限裁空：面板给出文案而不是一块空白 */
    { label: '无候选（空态）', props: { modelValue: '', options: [], emptyText: '没有匹配的账号' } },
  ],
  Cascader: [
    { label: '未选占位', props: { modelValue: [], placeholder: '请选择部门层级' } },
    { label: '选中分公司', props: { modelValue: [2, 21] } },
    /* 空候选：部门树被权限裁空时列出「暂无可选层级」，而不是一块空白面板 */
    { label: '无层级（空态）', props: { options: [], emptyText: '当前范围没有可选层级' } },
  ],
  TreeSelect: [
    /* 数据范围为空的账号是真实存在的分支：展开后面板要给出文案，不能只剩一片空白 */
    { label: '空树（展开可见空态）', props: { data: [], emptyText: '当前角色未分配数据范围' } },
    { label: '禁用', props: { disabled: true } },
    /* 后端直出 { id, name, children }：靠 fieldNames 映射，选中值仍是 id */
    {
      label: '后端字段映射',
      props: {
        modelValue: 22,
        fieldNames: { key: 'id', title: 'name' },
        data: [
          { id: 2, name: '研发中心', children: [{ id: 21, name: '前端组' }, { id: 22, name: '后端组' }] },
          { id: 3, name: '财务部' },
        ] as never,
      },
    },
    /* 校验不通过：触发器红描边，与 Select / DatePicker 同一套语义 */
    { label: '校验不通过', props: { invalid: true, placeholder: '该字段必填' } },
  ],
  Checkbox: [
    { label: '未勾选', props: { modelValue: false } },
    { label: '半选态', props: { modelValue: false, indeterminate: true } },
  ],
  Mention: [
    { label: '单行高', props: { rows: 1, modelValue: '@林可 ' } },
    { label: '提及两人', props: { modelValue: '@罗德 @林可 ' } },
    /* 只读态：输入框灰化且不再弹出候选，与普通禁用输入框的读法一致 */
    { label: '只读', props: { disabled: true, modelValue: '@罗德 ' } },
    /* 无候选：任职范围内查不到人时面板给文案，与「输入为空」是两条分支 */
    { label: '无候选（空态）', props: { modelValue: '@', options: [], emptyText: '没有可提及的人' } },
  ],  InputNumber: [
    { label: '禁用', props: { disabled: true } },
    { label: '两位小数', props: { precision: 2, step: 0.01, modelValue: 12.34 } },
    { label: '空值占位', props: { modelValue: null, placeholder: '输入数量' } },
  ],
  /* 日期与时间族契约同形、差异维度集中在占位与格式，已整体迁到 demo-variants.curated-datetime.ts */
  InputPassword: [
    { label: '默认可见', props: { defaultVisible: true } },
    { label: '禁用', props: { disabled: true } },
    { label: '空值占位', props: { modelValue: '', placeholder: '请输入初始密码' } },
  ],
  InputTag: [
    /* max=3 / allowDuplicate 在两条标签的样本下都看不出差异（未达上限、也没重复项），
       改成标签数量与空态占位这两项目录里立刻可见的差别 */
    { label: '四个标签换行', props: { modelValue: ['系统管理', '监控管理', '系统工具', '审计日志'] } },
    { label: '空值带占位', props: { modelValue: [], placeholder: '输入后回车添加标签' } },
    { label: '单个标签', props: { modelValue: ['系统管理'] } },
    /* 只读保留正常外观与可选文本，禁用才整体灰化——两者并排才能看出差别 */
    { label: '只读不放叉号', props: { readonly: true, modelValue: ['系统管理', '监控管理'] } },
    { label: '一键清空全部', props: { allowClear: true, modelValue: ['系统管理', '监控管理', '系统工具'] } },
  ],
  CascaderPanel: [
    { label: '窄列宽', props: { columnWidth: 100 } },
    { label: '宽列宽', props: { columnWidth: 180 } },
    { label: '限高滚动', props: { maxHeight: 96, columnWidth: 140 } },
    /* 面板是内联的，空态与加载态在卡内直接可见；浮层式 Cascader 走同一渲染口径 */
    { label: '空选项', props: { options: [], emptyText: '该层级暂无可选项' } },
    { label: '加载中', props: { options: [], loading: true } },
  ],
  VerificationCode: [
    { label: '四位', props: { length: 4, modelValue: '1234' } },
    { label: '空值占位', props: { modelValue: '' } },
  ],
  Upload: [
    { label: '限制三个', props: { limit: 3 } },
    { label: '仅收图片', props: { accept: 'image/*' } },
    /* 选中后自动推进：进度条与「上传中 / 完成」状态由组件自身写回，不需要调用方再搭状态 */
    { label: '自动推进进度', props: { autoUpload: true, multiple: true } },
    /* 拖拽区是另一条入口：拖入文件与点击选择走同一条入列逻辑 */
    { label: '拖拽区', props: { drag: true, multiple: true, accept: 'image/*' } },
    /* 传 undefined 等于不传 fileList：组件自持列表，调用方不必先搭一层状态 */
    { label: '组件自持列表', props: { fileList: undefined } },
    /* 真实上传通道：给了 action 才走 XHR，并把失败落到 error 事件 */
    { label: '真实上传通道', props: { action: '/api/upload', fieldName: 'file', withCredentials: true } },
  ],
  Transfer: [
    { label: '自定义标题', props: { titles: ['待授权', '已授权'] } },
    { label: '全部已选', props: { modelValue: [1, 2, 3] } },
    { label: '可搜索', props: { searchable: true } },
    { label: '禁用', props: { disabled: true } },
    /* 两侧的分支不同：待选区空说明候选没了，已选区空说明还没挑，文案必须分开 */
    { label: '空待选', props: { data: [], modelValue: [], emptyText: ['暂无待选权限', '暂无已选权限'] } },
    { label: '加载中', props: { loading: true } },
  ],
  GridCol: [
    { label: '偏移六列', props: { span: 12, offset: 6 } },
    { label: '右侧推两列', props: { span: 12, push: 2 } },
    { label: '响应式窄屏', props: { span: 24, sm: 12 } },
  ],
  Radio: [
    { label: '禁用', props: { disabled: true } },
    { label: '未选中', props: { value: 'b', modelValue: 'a' } },
    { label: '长文案', props: { value: 'c', modelValue: 'c', label: '允许跨部门查看报表' } },
  ],
  RadioGroup: [
    {
      label: '三项竖排',
      props: { modelValue: 'b' },
      slots: {
        default: () => [
          h(Radio, { value: 'a', label: '选项 A' }),
          h(Radio, { value: 'b', label: '选项 B' }),
          h(Radio, { value: 'c', label: '选项 C' }),
        ],
      },
    },
    {
      label: '整组禁用',
      props: { modelValue: 'a' },
      slots: {
        default: () => [
          h(Radio, { value: 'a', label: '已选', disabled: true }),
          h(Radio, { value: 'b', label: '可选', disabled: true }),
        ],
      },
    },
  ],
  SearchForm: [
    { label: '加载态', props: { loading: true } },
    {
      label: '三字段检索',
      slots: {
        default: () => [
          h(TextInput, { modelValue: '', placeholder: '账号' }),
          h(TextInput, { modelValue: '', placeholder: '手机号' }),
          h(TextInput, { modelValue: '', placeholder: '部门' }),
        ],
      },
    },
  ],
  Segmented: [
    { label: '24 小时', props: { modelValue: '24h' } },
    { label: '带标题', props: { label: '时间范围', modelValue: '30d' } },
    { label: '末项选中', props: { modelValue: '90d' } },
  ],
  Slider: [
    { label: '区间双端', props: { range: true, modelValue: [20, 60] } },
    { label: '显示刻度', props: { showTicks: true, step: 10 } },
    { label: '低值', props: { modelValue: 5 } },
  ],
  Switch: [
    { label: '禁用', props: { disabled: true } },
    { label: '关态', props: { modelValue: false } },
    { label: '关态禁用', props: { modelValue: false, disabled: true } },
    { label: '加载中', props: { modelValue: true, loading: true } },
  ],
  /* Tree 基础格已把 checkable / multiple / defaultExpandAll / showLine 全打开，
     机械派生同值候选被剔除后只剩一条，这里补收起、过滤与单选三态 */
  Tree: [
    { label: '默认收起', props: { defaultExpandAll: false } },
    { label: '按关键词过滤', props: { filterText: '研发' } },
    { label: '单选不勾选', props: { checkable: false, multiple: false } },
    /* 远程树的两个真实分支：数据未到（骨架）与数据为空（文案），派生只给了 loading: true 一格 */
    { label: '空节点', props: { data: [], emptyText: '该分支下暂无子节点' } },
    /* 后端树常是 id / name / children，用 fieldNames 直接喂原始结构，不必逐层 map */
    {
      label: '后端字段名映射',
      props: {
        fieldNames: { key: 'id', label: 'name' },
        defaultExpandAll: true,
        data: [
          { id: 'g1', name: '总部', children: [{ id: 'g1a', name: '研发中心' }, { id: 'g1b', name: '产品中心' }] },
          { id: 'g2', name: '分公司', children: [{ id: 'g2a', name: '华东大区' }] },
        ],
      },
    },
    /* 父子不联动：权限树里「授了父菜单不连带全部子按钮」是常态 */
    { label: '父子不联动勾选', props: { checkable: true, checkStrictly: true, modelValue: [1] } },
    { label: '只展开总部', props: { defaultExpandAll: false, defaultExpandedKeys: [1] } },
  ],
  Select: [
    /* 嵌在表单网格里：下拉与字段标签、同行状态标签一起出现，
       才是后台表单里的真实占比，单独一个下拉看不出列宽与对齐。
       注意：示例宿主以默认插槽渲染，本格只走 slots；同时给 props 会被默认插槽整段覆盖，
       卡里就只剩一个下拉、看不到字段标签。 */
    {
      label: '表单网格内嵌',
      slots: {
        default: () => h('div', { style: 'display:grid;gap:8px;width:100%' }, [
          h('span', { style: 'font-size:var(--fs-caption);color:var(--ink-soft)' }, '所属部门'),
          h(SelectComp, { modelValue: '2', size: 'sm', options: [
            { label: '研发中心', value: '1' },
            { label: '财务部', value: '2' },
          ] }),
          h('div', { style: 'display:flex;align-items:center;gap:8px' }, [
            h('span', { style: 'font-size:var(--fs-caption);color:var(--ink-soft)' }, '状态'),
            h(StatusTag, { status: 1, size: 'sm' }),
          ]),
        ]),
      },
    },
    /* 档位：与 Form 同口径只重设 --control-h 与字号，与基础格并排可见高度与字号的差 */
    { label: '紧凑档位', props: { size: 'sm', modelValue: '1' } },
    /* 后端直出对象数组：键名是 id / name，靠 fieldNames 映射，调用方不必先逐条 map */
    {
      label: '后端字段映射',
      props: {
        modelValue: 2,
        fieldNames: { label: 'name', value: 'id' },
        options: [
          { id: 1, name: '研发中心' },
          { id: 2, name: '财务部' },
          { id: 3, name: '法务部' },
        ],
      },
    },
    /* 多选：后台筛选常一次选多个状态。标签平铺后触发区换行，是单选样本里看不到的形态 */
    {
      label: '多选平铺两个',
      props: {
        multiple: true,
        maxTagCount: 3,
        modelValues: ['1', '0'],
        options: [
          { label: '启用', value: '1' },
          { label: '停用', value: '0' },
          { label: '待审核', value: '2' },
          { label: '已冻结', value: '3' },
        ],
      },
    },
    {
      label: '超出折叠为 +N',
      props: {
        multiple: true,
        maxTagCount: 1,
        modelValues: ['1', '0', '2', '3'],
        options: [
          { label: '启用', value: '1' },
          { label: '停用', value: '0' },
          { label: '待审核', value: '2' },
          { label: '已冻结', value: '3' },
        ],
      },
    },
    /* 分组：连续同组选项在组首出一条小标题，标题不可选、不占键盘序号。
       展开面板才看得到，因此格内提示必须写明「点开看分组标题」。 */
    {
      label: '分组选项（展开可见）',
      props: {
        modelValue: 'sys-user',
        options: [
          { label: '用户管理', value: 'sys-user', group: '系统设置' },
          { label: '角色管理', value: 'sys-role', group: '系统设置' },
          { label: '字典管理', value: 'sys-dict', group: '系统设置' },
          { label: '内容审核', value: 'cms-audit', group: '内容运营' },
          { label: '栏目配置', value: 'cms-channel', group: '内容运营' },
          { label: '消息推送', value: 'msg-push', group: '运营工具' },
        ],
      },
    },
    /* 远程候选为空是常见分支：没有这一格，空态文案改坏了也没人发现 */
    { label: '无候选（空态）', props: { options: [], emptyText: '当前角色没有可分配的数据源' } },
  ],
}
