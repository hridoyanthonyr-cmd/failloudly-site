(() => {
  const api = window.Tawk_API = window.Tawk_API || {};
  const launcher = document.querySelector('.chat-launch');
  api.onLoad = () => {
    // The native launcher takes over when the widget is available on this domain.
    if (typeof api.isChatHidden === 'function' && !api.isChatHidden()) launcher.hidden = true;
  };
  document.addEventListener('click', event => {
    const link = event.target.closest('a[data-chat]');
    if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey ||
        event.ctrlKey || event.shiftKey || event.altKey || typeof api.maximize !== 'function') return;
    if (typeof api.showWidget === 'function') api.showWidget();
    api.maximize();
    event.preventDefault();
  });
  window.Tawk_LoadStart = new Date();
  const widget = document.createElement('script');
  widget.src = 'https://embed.tawk.to/6a897423cd95413441af6eff/1k0kerais';
  widget.async = true;
  widget.crossOrigin = 'anonymous';
  document.head.appendChild(widget);
})();
