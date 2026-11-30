(function (root) {
  'use strict';
  function calculate(date, count, rice) {
    const weekday = new Intl.DateTimeFormat('en-US', {timeZone:'Asia/Tokyo', weekday:'short'}).format(date);
    const friday = weekday === 'Fri';
    const freeRice = ['Tue','Thu','Sat'].includes(weekday);
    const base = friday ? 50 : 100;
    const extras = Math.max(0, count - 2) * 20;
    const riceCost = rice && !freeRice ? 10 : 0;
    return {weekday, service: friday ? 'ひとり鍋半額デー' : freeRice ? '雑炊無料サービス' : '通常', base, extras, riceCost, total: base + extras + riceCost};
  }
  if (typeof module !== 'undefined') module.exports = {calculate};
  if (typeof document === 'undefined') return;
  const form = document.querySelector('#hotpot-form'); if (!form) return;
  const $ = (id) => document.getElementById(id);
  function current() {
    const now = new Date();
    const ingredients = [...form.querySelectorAll('input[name="ingredient"]:checked')].map(el => ({name:el.value,quantity:1}));
    const rice = form.elements.rice.checked;
    const price = calculate(now, ingredients.length, rice);
    return {orderer:form.elements.customer.value.trim() || '未指定', orderedAt:now.toISOString(), timezone:'Asia/Tokyo', base:form.elements.base.value, soup:form.elements.soup.value, ingredients, rice, service:price.service, totalMMC:price.total, breakdown:{base:price.base,extraIngredients:price.extras,rice:price.riceCost}, price};
  }
  function update() {
    const data=current();
    $('hotpot-service').textContent = data.price.weekday === 'Fri' ? '本日ひとり鍋半額！ 基本セット50 MMC' : ['Tue','Thu','Sat'].includes(data.price.weekday) ? '本日〆の雑炊サービス！' : '本日は通常価格です。';
    $('hotpot-base-price').textContent = data.price.base;
    $('hotpot-base-offer').hidden = data.price.weekday !== 'Fri';
    for (const label of form.querySelectorAll('.hotpot-base-card__price')) label.textContent = `${data.price.base} MMC`;
    $('hotpot-total').textContent = `${data.totalMMC} MMC`;
    $('hotpot-summary').textContent = `基本 ${data.price.base} + 追加具材 ${data.price.extras} + 雑炊 ${data.price.riceCost} MMC（具材 ${data.ingredients.length}品）`;
    $('hotpot-error').textContent = data.ingredients.length < 2 ? '具材を2品以上選んでください。' : '';
    $('hotpot-confirmation').textContent = '';
  }
  form.addEventListener('input', update); form.addEventListener('change', update);
  form.addEventListener('submit', event => {
    event.preventDefault(); const data=current();
    if (data.ingredients.length < 2) { $('hotpot-error').textContent='具材を2品以上選んでください。'; return; }
    delete data.price;
    $('hotpot-confirmation').textContent=`${data.orderer}さんの注文：${data.base}、${data.soup}、${data.ingredients.map(item => item.name).join('・')}、${data.rice ? '〆の雑炊あり' : '雑炊なし'}。${data.service}、合計${data.totalMMC} MMC。購入・保存・自動投稿は行いません。`;
  });
  update();
})(globalThis);
