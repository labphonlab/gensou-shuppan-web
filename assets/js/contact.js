/* お問い合わせフォーム
   ご用件に応じて必要な項目だけを表示し、送信時に Google フォームの項目へ組み直して送る。
   Google フォームは CORS を返さないため no-cors で送り、成否は通信エラーの有無だけで判断する。
   JavaScript が無効なときは、フォームがそのまま Google フォームへ送信される（内容欄だけが届く）。 */
(function () {
  var cfg = window.GS_CONTACT || {topics: {}, apps: {}};
  var form = document.getElementById('contact-form');
  if (!form) return;
  var $ = function (id) { return document.getElementById(id); };
  var topic = $('f-topic'), status = $('form-status'), submit = $('f-submit');
  var F = {name: $('f-name').name, email: $('f-email').name, subject: $('h-subject').name,
           type: $('h-type').name, body: $('f-body').name};

  var hints = {
    errata: '誤りの内容と、正しいと思われる記述をお書きください。',
    files: '実行したファイル名、表示されたエラーの全文、お使いの環境（OS・Praat や R のバージョン）をお書きください。',
    app: '操作の手順、期待した動作、実際に起きたことの順にお書きください。',
    adoption: '対象の書籍・アプリ、授業や研究室の規模、ご検討の時期をお書きください。',
    request: 'ご依頼の内容、日程、対象（人数・形式）、ご予算が決まっていればお書きください。',
    research: '研究の目的、扱うデータ、ご相談したい点をお書きください。',
    tools: '対象のツールと、使いたい場面（授業・研究）をお書きください。'
  };

  function need() { return (cfg.topics[topic.value] || {}).need || 'free'; }

  function update() {
    var n = need();
    form.querySelectorAll('[data-need]').forEach(function (el) {
      var show = el.getAttribute('data-need').split(' ').indexOf(n) >= 0;
      el.hidden = !show;
    });
    $('f-body-hint').textContent = hints[topic.value] || 'できるだけ具体的にお書きください。';
  }

  // URL の ?topic=…&item=… で初期値を入れる（サポートページからのリンク用）
  var q = new URLSearchParams(location.search);
  if (q.get('topic') && cfg.topics[q.get('topic')]) topic.value = q.get('topic');
  var item = q.get('item');
  if (item) {
    [$('f-book'), $('f-app'), $('f-tool')].forEach(function (sel) {
      for (var i = 0; i < sel.options.length; i++) {
        var o = sel.options[i];
        if (o.value && (o.value === item || o.value.indexOf(item) >= 0)) { sel.value = o.value; break; }
      }
    });
  }
  topic.addEventListener('change', update);
  update();

  function show(kind, msg) {
    status.className = 'form-status show ' + kind;
    status.innerHTML = msg;
  }

  function invalid(el, msg) {
    show('err', msg);
    el.focus();
    return false;
  }

  function validate() {
    var n = need();
    if (n === 'book' && !$('f-book').value) return invalid($('f-book'), '対象の書籍を選んでください。');
    if (n === 'app' && !$('f-app').value) return invalid($('f-app'), '対象のアプリを選んでください。');
    if (!$('f-body').value.trim()) return invalid($('f-body'), '内容をご記入ください。');
    var em = $('f-email');
    if (em.value && !em.checkValidity()) return invalid(em, 'メールアドレスの形式をご確認ください。');
    if (!$('f-agree').checked) return invalid($('f-agree'), 'プライバシーポリシーへの同意が必要です。');
    return true;
  }

  function compose() {
    var t = cfg.topics[topic.value] || {label: 'その他', type: 'その他'};
    var n = need(), target = '', lines = ['【ご用件】' + t.label];
    if (n === 'book') {
      target = $('f-book').value;
      lines.push('【書籍】' + target);
      if ($('f-where').value) lines.push('【該当箇所】' + $('f-where').value);
    } else if (n === 'app') {
      target = cfg.apps[$('f-app').value] || $('f-app').value;
      lines.push('【アプリ】' + target);
      if ($('f-env').value) lines.push('【バージョン・端末】' + $('f-env').value);
    } else if (n === 'tool' && $('f-tool').value) {
      target = $('f-tool').value;
      lines.push('【ツール】' + target);
    }
    if ((n === 'free' || n === 'tool') && $('f-org').value) lines.push('【ご所属】' + $('f-org').value);
    lines.push('', $('f-body').value.trim(), '', '―', '送信元: ' + location.href, 'ブラウザ: ' + navigator.userAgent);
    var p = new URLSearchParams();
    p.append(F.name, $('f-name').value.trim());
    p.append(F.email, $('f-email').value.trim());
    p.append(F.subject, '[' + t.label + ']' + (target ? ' ' + target : ''));
    p.append(F.type, t.type);
    p.append(F.body, lines.join('\n'));
    return p;
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (!validate()) return;
    var thanks = form.getAttribute('data-thanks') || '../contact/thanks/';
    if (form.website && form.website.value) { location.href = thanks; return; } // 迷惑送信
    submit.disabled = true;
    submit.textContent = '送信しています…';
    fetch(form.action, {method: 'POST', mode: 'no-cors', body: compose()})
      .then(function () { location.href = thanks; })
      .catch(function () {
        submit.disabled = false;
        submit.textContent = '送信する';
        show('err', '送信できませんでした。通信環境をご確認のうえ、もう一度お試しください。続けて失敗する場合は、<a href="' +
          form.action.replace('formResponse', 'viewform') + '">Google フォームの画面</a>からお送りください。');
      });
  });
})();
