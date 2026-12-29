(() => {
  const bar = document.getElementById('blog-topics');
  const entries = [...document.querySelectorAll('.blog-index .post-preview')];
  if (!bar || !entries.length) return;
  const counts = new Map([['전체', entries.length]]);
  for (const entry of entries) {
    const topic = entry.querySelector('.entry-topic').textContent.trim();
    entry.dataset.topic = topic;
    counts.set(topic, (counts.get(topic) || 0) + 1);
  }
  for (const [topic, count] of counts) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = topic + ' ';
    const badge = document.createElement('span');
    badge.textContent = count;
    button.append(badge);
    button.setAttribute('aria-pressed', String(topic === '전체'));
    button.addEventListener('click', () => {
      for (const item of entries) item.hidden = topic !== '전체' && item.dataset.topic !== topic;
      for (const tab of bar.children) tab.setAttribute('aria-pressed', String(tab === button));
    });
    bar.append(button);
  }
  bar.hidden = false;
})();
