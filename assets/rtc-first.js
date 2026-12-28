'use strict';
(() => {
  const get = id => document.getElementById(id);
  const steps = [
    ['我在看直播', false, '我看到“申请发言”', '主播的声音一直传到我的电脑。我还没有发言资格。先让负责记名单的业务后台知道我想说话。', '申请发言'],
    ['等待同意', false, '我看到“等待批准”', '业务后台已把申请告诉主播。这条消息只问能不能发言，没有传过去我的声音。', '主播同意，开通发言'],
    ['我正在连麦', true, '我看到“可以发言”', '媒体服务器已按业务后台的通知给我开通了发言。现在两人能对话。试着说一句，再猜下麦会改变什么。', '请收回发言资格'],
    ['请收回发言资格', true, '我看到“正在下麦”', '我的电脑发出了请求，业务后台正在联系媒体服务器。服务器还没有执行。假如电脑继续送新声音，会发生什么？', '收回资格，让答复晚到'],
    ['收回资格后答复迟到', false, '我看到“正在下麦”', '媒体服务器已开始拦住我的新声音，给业务后台的答复还没到。再试发一次。只看我的屏幕能区分这两步吗？', '让答复送达'],
    ['下麦已确认', false, '我看到“已下麦”', '业务后台收到了确认，也通知了我的电脑。主播又切了一刀，我仍然可以看和听。现在试着发一句，验证下麦的结果。', '再试一次']
  ];
  let index = 0;
  function log(text) {
    const row = document.createElement('li');
    row.textContent = text;
    get('record').append(row);
  }
  function render() {
    const [title, allowed, notice, reason, next] = steps[index];
    if (!index) get('record').replaceChildren();
    document.querySelectorAll('.progress i').forEach((line, i) => {
      line.classList.toggle('done', i <= index);
    });
    get('stage').textContent = title;
    get('permission').textContent = allowed ? '允许发言' : '拦住新声音';
    get('say').classList.toggle('enabled', allowed);
    get('arrow').textContent = allowed ? '→' : '×';
    get('notice').textContent = notice;
    get('reason').textContent = reason;
    get('advance').textContent = next;
    get('heard').textContent = '';
    log(title + '。' + notice + '。');
  }
  get('advance').addEventListener('click', () => {
    index = (index + 1) % steps.length;
    render();
  });
  get('reset').addEventListener('click', () => { index = 0; render(); });
  get('probe').addEventListener('click', () => {
    const result = steps[index][1]
      ? '主播听到了新发的“西瓜甜吗”。媒体服务器允许转送。'
      : '主播没听到新发的“西瓜甜吗”。媒体服务器拦住了这句。';
    log(result);
    get('heard').textContent = result + '我仍然能听见主播。';
  });
  render();
  get('demo').hidden = false;
  const cover = get('cover');
  cover.hidden = false;
  cover.addEventListener('click', () => {
    const hidden = !get('demo').hidden;
    get('demo').hidden = hidden;
    cover.setAttribute('aria-expanded', String(!hidden));
    cover.textContent = hidden ? '展开练习图' : '收起练习图';
    if (!hidden) get('advance').focus();
  });
})();
