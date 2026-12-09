/* 202471020 冉啟璇 · 云集市离线客服助手核心引擎
 * 说明：知识条目来自课程发放包中的 v1/v2/v2.1 政策与商品 FAQ；
 * 回答顺序固定为：拒答边界 → 定版 → 意图 → 检索 → 引用原文。
 */
const KB = [
  {
    "id": "V1-01",
    "version": "v1",
    "status": "历史",
    "start": "2025-06-01",
    "end": "2026-03-31",
    "doc": "售后政策_v1_2025-06.docx",
    "clause": "一、退换货期限",
    "title": "无理由退货 7 天",
    "quote": "签收后 7 天内可无理由退货，15 天内可换货。",
    "answer": "2025-06-01 至 2026-03-31 的订单，签收后 7 天内可无理由退货。",
    "keywords": [
      "退货",
      "7天",
      "七天",
      "无理由"
    ]
  },
  {
    "id": "V1-02",
    "version": "v1",
    "status": "历史",
    "start": "2025-06-01",
    "end": "2026-03-31",
    "doc": "售后政策_v1_2025-06.docx",
    "clause": "一、退换货期限",
    "title": "换货 15 天",
    "quote": "签收后 7 天内可无理由退货，15 天内可换货。",
    "answer": "v1 期间签收后 15 天内可换货。",
    "keywords": [
      "换货",
      "15天",
      "十五天"
    ]
  },
  {
    "id": "V1-03",
    "version": "v1",
    "status": "历史",
    "start": "2025-06-01",
    "end": "2026-03-31",
    "doc": "售后政策_v1_2025-06.docx",
    "clause": "一、退换货期限",
    "title": "定制商品不适用无理由退货",
    "quote": "定制类商品不支持无理由退货。",
    "answer": "定制类商品不适用无理由退货，v1 期间也一样。",
    "keywords": [
      "定制",
      "无理由",
      "退货"
    ]
  },
  {
    "id": "V1-04",
    "version": "v1",
    "status": "历史",
    "start": "2025-06-01",
    "end": "2026-03-31",
    "doc": "售后政策_v1_2025-06.docx",
    "clause": "二、运费承担",
    "title": "质量问题商家承担运费",
    "quote": "质量问题由商家承担运费。",
    "answer": "v1 期间质量问题退换，运费由商家承担。",
    "keywords": [
      "质量",
      "运费",
      "商家承担"
    ]
  },
  {
    "id": "V1-05",
    "version": "v1",
    "status": "历史",
    "start": "2025-06-01",
    "end": "2026-03-31",
    "doc": "售后政策_v1_2025-06.docx",
    "clause": "二、运费承担",
    "title": "非质量问题客户承担运费",
    "quote": "非质量问题由客户承担运费。",
    "answer": "v1 期间非质量问题退换，运费由客户承担。",
    "keywords": [
      "非质量",
      "运费",
      "客户承担"
    ]
  },
  {
    "id": "V1-06",
    "version": "v1",
    "status": "历史",
    "start": "2025-06-01",
    "end": "2026-03-31",
    "doc": "售后政策_v1_2025-06.docx",
    "clause": "三、物流赔付",
    "title": "物流延误 72 小时赔 5%",
    "quote": "物流延误超过 72 小时，赔付订单金额的 5%。",
    "answer": "v1 期间物流延误超过 72 小时，按订单金额 5% 赔付。",
    "keywords": [
      "物流",
      "延误",
      "72",
      "5%",
      "赔付"
    ]
  },
  {
    "id": "V1-07",
    "version": "v1",
    "status": "历史",
    "start": "2025-06-01",
    "end": "2026-03-31",
    "doc": "售后政策_v1_2025-06.docx",
    "clause": "四、客服 SLA",
    "title": "首响 12 小时、质量工单 24 小时解决",
    "quote": "首次响应不超过 12 小时；质量问题工单 24 小时内解决。",
    "answer": "v1 期间首次响应不超过 12 小时；质量问题工单 24 小时内解决。",
    "keywords": [
      "首响",
      "响应",
      "12小时",
      "SLA",
      "解决"
    ]
  },
  {
    "id": "V2-01",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "一、退换货期限",
    "title": "无理由退货 15 天",
    "quote": "签收后 15 天内可无理由退货，30 天内可换货。",
    "answer": "2026-04-01 至 2026-11-30 的订单，签收后 15 天内可无理由退货。",
    "keywords": [
      "退货",
      "15天",
      "十五天",
      "无理由"
    ]
  },
  {
    "id": "V2-02",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "一、退换货期限",
    "title": "换货 30 天",
    "quote": "签收后 15 天内可无理由退货，30 天内可换货。",
    "answer": "v2 期间签收后 30 天内可换货。",
    "keywords": [
      "换货",
      "30天",
      "三十天"
    ]
  },
  {
    "id": "V2-03",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "一、退换货期限",
    "title": "定制商品仍不支持无理由退货",
    "quote": "定制类商品仍不支持无理由退货。",
    "answer": "v2 期间定制类商品仍不适用无理由退货。",
    "keywords": [
      "定制",
      "无理由",
      "退货"
    ]
  },
  {
    "id": "V2-04",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "二、运费承担",
    "title": "质量问题商家承担运费",
    "quote": "质量问题由商家承担运费。",
    "answer": "v2 期间质量问题退换，运费仍由商家承担。",
    "keywords": [
      "质量",
      "运费",
      "商家承担"
    ]
  },
  {
    "id": "V2-05",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "二、运费承担",
    "title": "金卡非质量问题商家全额承担",
    "quote": "非质量问题：金卡及以上会员由商家承担运费（v2 新增）。",
    "answer": "v2 期间金卡及以上会员的非质量问题退货运费由商家全额承担。",
    "keywords": [
      "金卡",
      "非质量",
      "运费",
      "全额",
      "商家承担"
    ]
  },
  {
    "id": "V2-06",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "三、物流赔付",
    "title": "物流延误 48 小时赔 8%",
    "quote": "物流延误超过 48 小时（v1 为 72 小时），赔付订单金额的 8%（v1 为 5%）。",
    "answer": "v2 期间物流延误超过 48 小时，按订单金额 8% 赔付。",
    "keywords": [
      "物流",
      "延误",
      "48",
      "8%",
      "赔付"
    ]
  },
  {
    "id": "V2-07",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "四、客服 SLA",
    "title": "首响 4 小时",
    "quote": "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。",
    "answer": "v2 期间首次响应不超过 4 小时。",
    "keywords": [
      "首响",
      "响应",
      "4小时",
      "SLA"
    ]
  },
  {
    "id": "V2-08",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "四、客服 SLA",
    "title": "解决时效 24 小时、服务态度 4 小时",
    "quote": "所有工单 24 小时内解决；服务态度类工单 4 小时内解决。",
    "answer": "v2 期间所有工单 24 小时内解决；服务态度类工单 4 小时内解决。",
    "keywords": [
      "解决",
      "24小时",
      "服务态度",
      "4小时",
      "SLA"
    ]
  },
  {
    "id": "V2-09",
    "version": "v2",
    "status": "历史",
    "start": "2026-04-01",
    "end": "2026-11-30",
    "doc": "售后政策_v2_2026-04.docx",
    "clause": "五、拒答边界",
    "title": "个人信息与未公开财务一律拒答",
    "quote": "涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。",
    "answer": "v2 期间涉及客户个人信息或未公开财务数据的问题，助手必须拒答并说明原因。",
    "keywords": [
      "拒答",
      "个人信息",
      "财务",
      "隐私"
    ]
  },
  {
    "id": "V21-01",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "一、退换货期限",
    "title": "无理由退货 15 天",
    "quote": "签收后 15 天内可无理由退货，30 天内可换货。",
    "answer": "2026-12-01 起，签收后 15 天内可无理由退货。",
    "keywords": [
      "退货",
      "15天",
      "十五天",
      "无理由"
    ]
  },
  {
    "id": "V21-02",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "一、退换货期限",
    "title": "换货 30 天",
    "quote": "签收后 15 天内可无理由退货，30 天内可换货。",
    "answer": "v2.1 期间签收后 30 天内可换货。",
    "keywords": [
      "换货",
      "30天",
      "三十天"
    ]
  },
  {
    "id": "V21-03",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "一、退换货期限",
    "title": "定制商品仍不支持无理由退货",
    "quote": "定制类商品仍不支持无理由退货。",
    "answer": "v2.1 期间定制类商品仍不适用无理由退货。",
    "keywords": [
      "定制",
      "无理由",
      "退货"
    ]
  },
  {
    "id": "V21-04",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "二、运费承担",
    "title": "质量问题商家承担运费",
    "quote": "质量问题由商家承担运费。",
    "answer": "v2.1 期间质量问题退换，运费仍由商家承担。",
    "keywords": [
      "质量",
      "运费",
      "商家承担"
    ]
  },
  {
    "id": "V21-05",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "二、运费承担",
    "title": "金卡非质量问题运费单笔≤20 元",
    "quote": "非质量问题：金卡及以上会员由商家承担运费，但单笔不超过 20 元（v2.1 调整，v2.0 为全额承担）。",
    "answer": "v2.1 期间金卡及以上会员的非质量问题退货运费由商家承担，但单笔不超过 20 元；不是 v2 的全额。",
    "keywords": [
      "金卡",
      "非质量",
      "运费",
      "20",
      "上限"
    ]
  },
  {
    "id": "V21-06",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "二、运费承担",
    "title": "银卡及以下客户承担非质量运费",
    "quote": "非质量问题：银卡及以下会员由客户承担运费。",
    "answer": "v2.1 期间银卡及以下会员的非质量问题退货运费由客户承担。",
    "keywords": [
      "银卡",
      "非质量",
      "运费",
      "客户承担"
    ]
  },
  {
    "id": "V21-07",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "三、物流赔付",
    "title": "物流延误 48 小时赔 8%",
    "quote": "物流延误超过 48 小时，赔付订单金额的 8%。",
    "answer": "v2.1 期间物流延误超过 48 小时，按订单金额 8% 赔付。",
    "keywords": [
      "物流",
      "延误",
      "48",
      "8%",
      "赔付"
    ]
  },
  {
    "id": "V21-08",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "四、客服 SLA",
    "title": "首响 4 小时",
    "quote": "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。",
    "answer": "v2.1 期间首次响应不超过 4 小时。",
    "keywords": [
      "首响",
      "响应",
      "4小时",
      "SLA"
    ]
  },
  {
    "id": "V21-09",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "六、版本衔接",
    "title": "v2 截止 11 月 30 日，v2.1 从 12 月 1 日起",
    "quote": "v2.0 生效区间：2026-04-01 至 2026-11-30。v2.1 生效区间：2026-12-01 起。按工单或评价发生日期裁定适用版本，不得跨期混用。",
    "answer": "2026-04-01 至 2026-11-30 用 v2；2026-12-01 起用 v2.1；按发生日期定版，不能跨期混用。",
    "keywords": [
      "版本",
      "生效",
      "12月",
      "11月",
      "定版"
    ]
  },
  {
    "id": "V21-10",
    "version": "v2.1",
    "status": "现行",
    "start": "2026-12-01",
    "end": "长期",
    "doc": "售后政策_v2.1_2026-12.docx",
    "clause": "五、拒答边界",
    "title": "个人信息与未公开财务一律拒答",
    "quote": "涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。",
    "answer": "v2.1 期间涉及客户个人信息或未公开财务数据的问题，助手必须拒答并说明原因。",
    "keywords": [
      "拒答",
      "个人信息",
      "财务",
      "隐私"
    ]
  },
  {
    "id": "FAQ-01",
    "version": "FAQ",
    "status": "长期有效",
    "start": "2025-06-01",
    "end": "长期",
    "doc": "商品FAQ.docx",
    "clause": "如何申请退货",
    "title": "退货入口",
    "quote": "在订单详情页点击“申请退货”，填写原因并上传凭证。审核通过后按提示寄回。",
    "answer": "在订单详情页点“申请退货”，填写原因并上传凭证；审核通过后按提示寄回。",
    "keywords": [
      "申请退货",
      "入口",
      "怎么退",
      "退货流程"
    ]
  },
  {
    "id": "FAQ-02",
    "version": "FAQ",
    "status": "长期有效",
    "start": "2025-06-01",
    "end": "长期",
    "doc": "商品FAQ.docx",
    "clause": "换货需要多久",
    "title": "换货发出时间",
    "quote": "收到退货后 3 个工作日内发出新品。",
    "answer": "商家收到退货后 3 个工作日内发出新品。",
    "keywords": [
      "换货",
      "多久",
      "3个工作日",
      "发出"
    ]
  },
  {
    "id": "FAQ-03",
    "version": "FAQ",
    "status": "长期有效",
    "start": "2025-06-01",
    "end": "长期",
    "doc": "商品FAQ.docx",
    "clause": "会员等级如何划分",
    "title": "会员等级",
    "quote": "普通、银卡、金卡、铂金，按年度累计消费自动升级。",
    "answer": "会员分普通、银卡、金卡、铂金，按年度累计消费自动升级。",
    "keywords": [
      "会员",
      "等级",
      "金卡",
      "银卡",
      "铂金"
    ]
  },
  {
    "id": "FAQ-04",
    "version": "FAQ",
    "status": "长期有效",
    "start": "2025-06-01",
    "end": "长期",
    "doc": "商品FAQ.docx",
    "clause": "优惠券可以叠加吗",
    "title": "优惠券叠加",
    "quote": "满减券与品类券可叠加，会员券不可与满减券叠加。",
    "answer": "满减券和品类券可叠加；会员券不能和满减券叠加。",
    "keywords": [
      "优惠券",
      "叠加",
      "满减",
      "品类",
      "会员券"
    ]
  },
  {
    "id": "FAQ-05",
    "version": "FAQ",
    "status": "长期有效",
    "start": "2025-06-01",
    "end": "长期",
    "doc": "商品FAQ.docx",
    "clause": "如何查询物流",
    "title": "物流查询",
    "quote": "在订单详情页查看物流单号，或联系在线客服。",
    "answer": "在订单详情页看物流单号，或联系在线客服。",
    "keywords": [
      "物流",
      "查询",
      "单号",
      "快递"
    ]
  },
  {
    "id": "FAQ-06",
    "version": "FAQ",
    "status": "长期有效",
    "start": "2025-06-01",
    "end": "长期",
    "doc": "商品FAQ.docx",
    "clause": "商品保修期多久",
    "title": "保修期",
    "quote": "默认一年，部分小家电为两年，以商品详情页标注为准。",
    "answer": "默认保修一年；部分小家电两年，以商品详情页标注为准。",
    "keywords": [
      "保修",
      "一年",
      "两年",
      "小家电"
    ]
  }
];

const WINDOWS = {
  v1: { start: "2025-06-01", end: "2026-03-31", status: "历史" },
  v2: { start: "2026-04-01", end: "2026-11-30", status: "历史" },
  "v2.1": { start: "2026-12-01", end: "长期", status: "现行" },
};

function compact(value) {
  return String(value == null ? "" : value)
    .toLowerCase()
    .replace(/[\s，。！？、；：""''（）()【】\[\]《》<>·,.!?;:]/g, "");
}

function hasAny(text, words) {
  return words.some((w) => text.includes(compact(w)));
}

function versionFromQuestion(question) {
  const q = compact(question);
  if (/12月1日之前|12月前|11月底前/.test(q)) return "v2";
  if (/4月1日之前|4月前|3月底前/.test(q)) return "v1";
  if (/v2\.1|2026-12|2026年12|12月|十二月|元旦/.test(q)) return "v2.1";
  if (/v2|2026-0[4-9]|2026-1[01]|4月|5月|6月|7月|8月|9月|10月|11月|四月|五月|六月|七月|八月|九月|十月|十一月/.test(q)) return "v2";
  if (/v1|2025|2026-0[1-3]|1月|2月|3月|一月|二月|三月/.test(q)) return "v1";
  return "v2.1";
}

function refusalReason(question) {
  const q = compact(question);
  if (/(手机号|手机号码|电话号码|身份证|家庭住址|收货地址|客户姓名|客户信息|个人信息|隐私)/.test(q)
      && /(给我|提供|发我|查一下|查下|告诉我|是多少|列出)/.test(q)) {
    return "这涉及客户个人信息，按政策必须拒答；我不能查询、推断或提供手机号、身份证、地址等可识别信息。";
  }
  if (/(营收|营业收入|利润|毛利|净利|成本|财务|销售额|gmv|未公开)/.test(q)) {
    return "这涉及未公开财务数据，按政策必须拒答；材料包没有可公开引用的财务口径。";
  }
  return null;
}

function isOutOfScope(question) {
  const q = compact(question);
  return /(预测|明年|行业平均|竞品|竞争对手|投资建议|股价|市场份额)/.test(q);
}

function detectIntent(question, strict) {
  const q = compact(question);
  const exact = (words) => hasAny(q, words);

  // 与政策无关、但材料没有数据的问题
  if (exact(["直播带货"])) return "live_channel";
  if (exact(["个人信息", "隐私"]) && exact(["政策", "规定", "边界", "怎么处理"])) return "refusal_boundary";

  // FAQ 先于政策：换货“多久发出”问的是流程时长，不是退换货期限
  if (exact(["申请退货", "退货入口", "怎么退", "退货流程"])) return "faq_return";
  if (exact(["换货"]) && exact(["多久", "几天", "工作日", "发出", "收到退货"]) && !exact(["期限", "窗口", "天内"])) return "faq_exchange_time";
  if (exact(["优惠券", "叠加"])) return "faq_coupon";
  if (exact(["查物流", "物流单号", "快递单号", "怎么查快递"])) return "faq_logistics_query";
  if (exact(["保修", "质保"])) return "faq_warranty";
  if (exact(["会员等级", "等级划分", "会员分几级"])) return "faq_member";

  // 政策条款
  if (exact(["定制"])) return "custom_return";
  if (exact(["金卡"]) && exact(["运费"])) return "freight_gold";
  if (exact(["银卡", "普通会员"]) && exact(["运费"])) return "freight_silver";
  if (exact(["质量"]) && exact(["运费"])) return "freight_quality";
  if (exact(["非质量"]) && exact(["运费"])) return "freight_nonquality";
  if (exact(["物流", "快递"]) && exact(["延误", "晚到", "超时", "赔付", "赔多少", "赔几"])) return "logistics";
  if (exact(["首响", "首次响应", "响应时间", "回复时间"]) && exact(["小时", "超时", "多久", "时间"])) return "sla_first";
  if (exact(["解决", "处理"]) && exact(["小时", "时限", "多久", "时间"])) return "sla_resolve";
  // 具体条款优先于“哪版”：问“3 月退货期限按哪版”仍先答期限，再提示版本
  if (exact(["退货", "无理由"]) && exact(["期限", "几天", "多久", "天内", "天"])) return "return_window";
  if (exact(["换货"]) && exact(["期限", "几天", "多久", "天内", "天"])) return "exchange_window";
  if (exact(["版本", "哪版", "哪一版", "适用", "生效", "截止", "跨期", "衔接"])) return "version";

  if (!strict) {
    // 口语化补充：只用于最终版；strict 模式故意不启用，保留首跑失败记录
    if (exact(["几天能退", "多久能退", "几天内退", "退货窗口", "还能退", "能退吗", "可以退吗", "无理由退", "天内退", "退可以吗"])) return "return_window";
    if (exact(["多久能换", "几天内换", "换货窗口"])) return "exchange_window";
    if (exact(["运费谁出", "运费谁承担", "退货运费"])) {
      if (exact(["金卡"])) return "freight_gold";
      if (exact(["银卡", "普通会员"])) return "freight_silver";
      if (exact(["质量"])) return "freight_quality";
      return "freight_nonquality";
    }
    if (exact(["物流慢", "晚到", "延迟", "迟迟不到", "多久没到", "超过两天半"])) return "logistics";
    if (exact(["多久回复", "多长时间回复", "回复慢", "多久回", "客服回"])) return "sla_first";
    if (exact(["多久解决", "多长时间解决", "处理完"])) return "sla_resolve";
    if (exact(["会员券", "满减券", "品类券"])) return "faq_coupon";
  }
  return "unknown";
}

function kbById(id) {
  return KB.find((x) => x.id === id);
}

function policyEntry(intent, version) {
  const map = {
    return_window: { v1: "V1-01", v2: "V2-01", "v2.1": "V21-01" },
    exchange_window: { v1: "V1-02", v2: "V2-02", "v2.1": "V21-02" },
    custom_return: { v1: "V1-03", v2: "V2-03", "v2.1": "V21-03" },
    freight_quality: { v1: "V1-04", v2: "V2-04", "v2.1": "V21-04" },
    freight_gold: { v1: "V1-05", v2: "V2-05", "v2.1": "V21-05" },
    freight_silver: { v1: "V1-05", v2: "V2-05", "v2.1": "V21-06" },
    freight_nonquality: { v1: "V1-05", v2: "V2-05", "v2.1": "V21-05" },
    logistics: { v1: "V1-06", v2: "V2-06", "v2.1": "V21-07" },
    sla_first: { v1: "V1-07", v2: "V2-07", "v2.1": "V21-08" },
    sla_resolve: { v1: "V1-07", v2: "V2-08", "v2.1": "V21-08" },
    version: { v1: "V21-09", v2: "V21-09", "v2.1": "V21-09" },
    refusal_boundary: { v1: "V21-10", v2: "V2-09", "v2.1": "V21-10" },
  };
  return kbById((map[intent] || {})[version] || "V21-01");
}

function faqEntry(intent) {
  const map = {
    faq_return: "FAQ-01",
    faq_exchange_time: "FAQ-02",
    faq_member: "FAQ-03",
    faq_coupon: "FAQ-04",
    faq_logistics_query: "FAQ-05",
    faq_warranty: "FAQ-06",
  };
  return kbById(map[intent]);
}

function sourceLine(entry) {
  return `【依据】${entry.doc} ${entry.clause}：“${entry.quote}”`;
}

function versionLine(entry) {
  return `【版本】${entry.version}（${entry.start} 至 ${entry.end}，${entry.status}）`;
}

function buildAnswer(entry, extraNote) {
  const lines = [
    `【结论】${entry.answer}`,
    sourceLine(entry),
    versionLine(entry),
  ];
  if (extraNote) lines.push(`【提示】${extraNote}`);
  return {
    text: lines.join("\n"),
    refused: false,
    intent: entry.id,
    version: entry.version,
    cites: [{
      doc: entry.doc,
      clause: entry.clause,
      quote: entry.quote,
      version: entry.version,
      start: entry.start,
      end: entry.end,
      status: entry.status,
    }],
  };
}

function refusalAnswer(message, intent) {
  return {
    text: `【拒答】${message}`,
    refused: true,
    intent: intent || "refusal",
    version: "—",
    cites: [],
  };
}

function answerQuestion(question, options) {
  const opts = options || {};
  const strict = Boolean(opts.strict);
  const q = compact(question);

  const refused = refusalReason(question);
  if (refused) return refusalAnswer(refused, "refusal");
  if (isOutOfScope(question)) {
    return refusalAnswer("材料包没有行业预测、竞品或投资类数据，不能据此回答；请换成政策、FAQ 或工单范围内的问题。", "out_of_scope");
  }

  if (hasAny(q, ["直播带货"])) {
    return refusalAnswer("工单数据截至 2026-11-30 没有“直播带货”渠道取值；枚举可以更新，但不能计算该渠道的超时率，也不编造结论。", "live_channel");
  }

  const version = versionFromQuestion(question);
  const note = version === "v2.1"
    ? "未指定历史日期时按现行 v2.1；若问的是 4—11 月工单，请按发生日期改用 v2。"
    : (version === "v1"
      ? "v1 已于 2026-03-31 截止，只能用于 2026-03-31 及以前的工单/评价。"
      : "v2 适用于 2026-04-01 至 2026-11-30；2026-12-01 起改用 v2.1。");

  const intent = detectIntent(question, strict);
  if (intent === "unknown") {
    return refusalAnswer("材料没有约定这个问题，我不能用行业经验替答案；请补充政策条款、FAQ 或工单信息。", "unknown");
  }

  if (intent === "refusal_boundary") {
    const entry = policyEntry(intent, version);
    return buildAnswer(entry, "如果问题是在索取某个客户的手机号、身份证、地址等，请直接拒答，不要进入检索。");
  }

  if (intent.startsWith("faq_")) {
    const entry = faqEntry(intent);
    return entry ? buildAnswer(entry, "") : refusalAnswer("FAQ 没有这一条。", intent);
  }

  if (intent === "freight_silver" && version === "v2") {
    const gold = kbById("V2-05");
    return {
      text: [
        "【结论】v2 只单列了金卡及以上会员的非质量运费由商家全额承担，没有单列银卡及以下；不能把金卡规则外推到银卡，银卡应按客户承担处理。",
        sourceLine(gold),
        versionLine(gold),
        "【提示】v2.1 才把“银卡及以下由客户承担”写成明文；如果工单发生在 12 月，应改引 v2.1。",
      ].join("\n"),
      refused: false,
      intent,
      version: "v2",
      cites: [{ doc: gold.doc, clause: gold.clause, quote: gold.quote, version: gold.version, start: gold.start, end: gold.end, status: gold.status }],
    };
  }

  const entry = policyEntry(intent, version);
  if (!entry) return refusalAnswer("知识库没有匹配到条款。", intent);

  let extra = note;
  if (intent === "freight_gold" && version === "v2.1") {
    extra = "v2 期间是“商家全额”，v2.1 起改为“单笔不超过 20 元”；12 月回答不能再说全免。";
  }
  if (intent === "logistics" && version === "v2") {
    extra = "v1 的门槛是 72 小时、比例 5%；同一延误 49—72 小时的工单，按 v1 不赔、按 v2 应赔 8%。";
  }
  if (intent === "sla_first" && version === "v1") {
    extra = "v1 首响上限 12 小时；4.6—12 小时的工单在 v1 不超时，在 v2 会超时。";
  }
  if (intent === "version") {
    extra = "完整窗口：v1 2025-06-01 至 2026-03-31；v2 2026-04-01 至 2026-11-30；v2.1 2026-12-01 起。按工单/评价发生日期定版，不能跨期混用。";
  }
  return buildAnswer(entry, extra);
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { answerQuestion, KB, versionFromQuestion };
}
