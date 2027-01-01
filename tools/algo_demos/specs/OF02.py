# 展示版代码与 labs/algorithms/leetcode-cpp/submit/OF02.hpp 等价（原文件压缩在 2 行，拆行便于逐行高亮；不改动 submit 原文件）
CODE = """\
#include <mutex>
class Singleton {
public:
    static Singleton& instance() {
        static Singleton value;
        return value;
    }
    Singleton(const Singleton&) = delete;
    Singleton& operator=(const Singleton&) = delete;
private:
    Singleton() = default;
};"""

LEGEND = [
    {"type": "fill", "color": "blue", "text": "正在调用 instance() 的线程"},
    {"type": "fill", "color": "green", "text": "已完成初始化 / 拿到同一实例地址"},
    {"type": "fill", "color": "orange", "text": "等待静态局部对象初始化完成"},
]

GENERATOR_JS = r"""
const threads = input.threads;
const frames = [];
let state = 'uninit'; // uninit | done
const addr = '0x1000';
const res = threads.map(() => '未调用');

const makeRow = (activeIdx, activeCls) =>
  threads.map((name, i) => ({
    v: `${name}:${res[i]}`,
    cls: i === activeIdx ? activeCls : (res[i] === addr ? 'answer' : (res[i] === '等待中' ? 'compare' : 'placeholder'))
  }));

frames.push({
  array: makeRow(-1, ''),
  arrayLabel: 'threads',
  line: 11,
  vars: { staticValue: '未初始化', addr: '尚未分配' },
  caption: '构造私有、拷贝/赋值删除；函数内静态变量尚未被首次调用触发',
  title: '初始状态：静态局部对象未创建',
  text: 'C++11 标准保证：多个线程同时首次进入 `static Singleton value;` 时，初始化只会执行一次，其他线程会自动阻塞等待。'
});

for (let i = 0; i < threads.length; i++) {
  if (state === 'uninit') {
    if (threads.length > 1) {
      for (let j = i + 1; j < threads.length; j++) res[j] = '等待中';
    }
    res[i] = '构造中';
    frames.push({
      array: makeRow(i, 'active'),
      arrayLabel: 'threads',
      line: 5,
      vars: { winner: threads[i], staticValue: '正在初始化', waiters: Math.max(0, threads.length - 1) },
      caption: `${threads[i]} 率先进入第 5 行执行唯一一次构造；其余线程被运行时同步阻塞`,
      title: `${threads[i]} 触发静态局部对象初始化`,
      text: `无需手写双重检查锁（DCL）。编译器会在函数内 \`static\` 变量旁生成线程安全的初始化守卫，确保只有 \`${threads[i]}\` 执行构造函数。`
    });
    state = 'done';
    res[i] = addr;
    frames.push({
      array: makeRow(i, 'answer'),
      arrayLabel: 'threads',
      line: 6,
      vars: { winner: threads[i], staticValue: '已就绪', returnAddr: addr },
      caption: `${threads[i]} 构造完成并得到引用 ${addr}`,
      title: `${threads[i]} 返回唯一实例 ${addr}`,
      text: `初始化完毕后标记为 ready，返回 \`value\` 的引用（地址 \`${addr}\`）。之后任何调用都不会再次执行构造函数。`
    });
  } else {
    res[i] = addr;
    frames.push({
      array: makeRow(i, 'answer'),
      arrayLabel: 'threads',
      lines: [5, 6],
      vars: { caller: threads[i], staticValue: '已就绪', returnAddr: addr },
      caption: `${threads[i]} 被唤醒/直接读取，跳过构造，返回同一地址 ${addr}`,
      title: `${threads[i]} 也拿到 ${addr}`,
      text: `守卫已为就绪态，\`${threads[i]}\` 直接返回同一个静态对象的引用 \`${addr}\`，不重复创建对象。`
    });
  }
}

frames.push({
  array: makeRow(-1, ''),
  arrayLabel: 'threads',
  line: 6,
  vars: { calls: threads.length, constructed: 1, allSame: 'true' },
  caption: `共 ${threads.length} 次并发调用：构造 1 次，全部返回同一地址 ${addr}`,
  title: '结束：所有线程共享同一实例',
  text: '拷贝构造与拷贝赋值均已 `= delete`，构造函数为 `private`，既防并发重复创建，也防外部复制出第二个实例。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const toks = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!toks.length) throw new Error('请输入线程名列表，如：T1 T2 T3');
if (toks.length > 6) throw new Error('最多演示 6 个线程');
return { threads: toks };
"""

SPEC = {
    "id": "OF02",
    "title": "OF02 线程安全单例模式（Meyers Singleton）",
    "code": CODE,
    "input_label": "选并发：",
    "custom_placeholder": "线程名（空格分隔，1~6 个），如：T1 T2 T3",
    "legend": LEGEND,
    "cases": [
        {"label": "3 线程并发首调", "input": {"threads": ["T1", "T2", "T3"]}, "customText": "T1 T2 T3"},
        {"label": "5 线程同时抢占", "input": {"threads": ["T1", "T2", "T3", "T4", "T5"]}, "customText": "T1 T2 T3 T4 T5"},
        {"label": "单线程单次调用", "input": {"threads": ["T1"]}, "customText": "T1"},
        {"label": "双线程先后调用", "input": {"threads": ["Main", "Worker"]}, "customText": "Main Worker"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
