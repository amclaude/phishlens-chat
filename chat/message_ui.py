"""Inline component that draws a message body and link preview cards.

User text reaches the browser as data only. The JS builds the DOM with
createElement and textContent, never innerHTML. Only a Low link gets an href.
"""
import streamlit as st

# The JS only replaces the content of this node, so the injected CSS stays.
HTML = '<div class="root"></div>'

CSS = """
.root { font-family: var(--st-font); color: var(--st-text-color); line-height: 1.6; }
.body { white-space: pre-wrap; overflow-wrap: anywhere; text-align: left; }
.body.right { text-align: right; }
.lnk { background: none; border: none; padding: 0; margin: 0; font: inherit; color: var(--st-link-color);
       text-decoration: underline; cursor: pointer; overflow-wrap: anywhere; display: inline; text-align: inherit; }
.cards { display: flex; flex-direction: column; gap: 0.5rem; }
.cards:not(:empty) { margin-top: 0.5rem; }
.card { display: block; width: 100%; min-width: 13rem; box-sizing: border-box; text-align: left; font: inherit;
        color: var(--st-text-color); text-decoration: none; cursor: pointer; padding: 0.5rem 0.75rem;
        border-radius: 0.5rem; border: 1px solid var(--st-border-color);
        background: var(--st-background-color); }
.card:hover { border-color: var(--st-primary-color); }
.host, .path { display: block; overflow-wrap: anywhere; }
.host { font-weight: 700; }
.path { font-size: 0.85em; opacity: 0.75; }
.badge { display: inline-block; margin-top: 0.35rem; padding: 0.1rem 0.5rem; border-radius: 999px;
         font-size: 0.75em; font-weight: 600; }
.badge.Low { background: rgba(46, 160, 67, 0.2); color: #2ea043; }
.badge.Medium { background: rgba(240, 136, 62, 0.2); color: #e07b00; }
.badge.High { background: rgba(248, 81, 73, 0.2); color: #e5484d; }
"""

JS = """
export default function ({ data, parentElement, setTriggerValue }) {
  const SAFE = /^https?:\\/\\//i;
  const align = data.align === 'right' ? ' right' : '';

  function linkEl(item, cls) {
    let el;
    if (item.href && SAFE.test(item.href)) {
      el = document.createElement('a');
      el.href = item.href;
      el.target = '_blank';
      el.rel = 'noopener noreferrer';
    } else {
      el = document.createElement('button');
      el.type = 'button';
      el.addEventListener('click', () => setTriggerValue('open', item.url));
    }
    el.className = cls;
    return el;
  }

  function part(cls, text) {
    const el = document.createElement('span');
    el.className = cls;
    el.textContent = text;
    return el;
  }

  const body = document.createElement('div');
  body.className = 'body' + align;
  for (const seg of data.segments) {
    if (seg.kind === 'link') {
      const el = linkEl(seg, 'lnk');
      el.textContent = seg.text;
      body.appendChild(el);
    } else {
      body.appendChild(document.createTextNode(seg.text));
    }
  }

  const cards = document.createElement('div');
  cards.className = 'cards';
  for (const card of data.cards) {
    const el = linkEl(card, 'card');
    el.append(part('host', card.host), part('path', card.path), part('badge ' + card.level, card.badge));
    cards.appendChild(el);
  }

  parentElement.querySelector('.root').replaceChildren(body, cards);
}
"""

message_body = st.components.v2.component("phishlens_message", html=HTML, css=CSS, js=JS)
