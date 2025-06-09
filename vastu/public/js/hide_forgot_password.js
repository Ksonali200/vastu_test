frappe.ready(() => {
  const waitForElement = (selector, callback) => {
    const el = document.querySelector(selector);
    if (el) {
      callback(el);
    } else {
      setTimeout(() => waitForElement(selector, callback), 100);
    }
  };

  waitForElement('.forgot-password-message', (el) => {
    el.style.display = 'none';
  });
});
