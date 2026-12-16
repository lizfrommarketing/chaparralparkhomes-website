// Contact form -> Web3Forms -> Follow Up Boss.
// Same route, access key and Follow Up Boss "Advanced" email-parser body as
// open-house.html and homes/index.html on elizabethvijan.com.
// On success the visitor goes to thank-you.html, as the old form did.
(function () {
  'use strict';
  var WEB3FORMS_ACCESS_KEY = '1ff039fc-a910-440b-8d4e-3c4bc914680b';
  var ENDPOINT = 'https://api.web3forms.com/submit';
  var LEAD_SOURCE = 'chaparralparkhomes.com Contact Form';
  var THANKS_URL = 'thank-you.html';

  var form = document.getElementById('contact-form');
  if (!form) return;
  var btn = document.getElementById('cf-submit');
  var status = document.getElementById('cf-status');

  function v(n) { var el = form.elements[n]; return el ? String(el.value || '').trim() : ''; }
  function showError(msg) {
    if (!status) return;
    status.hidden = false;
    status.textContent = msg;
  }

  // Follow Up Boss "Advanced" email-parser body (same format as open-house.html)
  function fubBody(d) {
    var notes = ['chaparralparkhomes.com contact form', 'Interested in: ' + d.interest];
    if (d.property_address) notes.push('Property address: ' + d.property_address);
    if (d.message) notes.push('Message: ' + d.message);
    var L = [
      'New lead activity notification', '',
      'First Name: ' + d.first_name,
      'Last Name: ' + d.last_name,
      'Email: ' + d.email,
      'Phone: ' + d.phone, '',
      'Source: ' + LEAD_SOURCE,
      'Source URL: ' + d.page_url,
      'Contacted: ',
      'Event Type: General Inquiry',
      'Lead Type: ',
      'Lead Stage: ',
      'Tags: Website Contact Form, chaparralparkhomes.com',
      'Message: ' + (d.message || ''),
      'Description: chaparralparkhomes.com contact form - ' + d.interest, '',
      'Background: ', '',
      'Property Street: ' + (d.property_address || ''), 'Property City: ', 'Property State: ', 'Property Postal Code: ',
      'Property MLS Number: ', 'Property Price: ', 'Property URL: ', 'Property Type: ', 'Property Bedrooms: ',
      'Property Bathrooms: ', 'Property Area: ', 'Property Lot: ', '',
      'Address Street: ', 'Address City: ', 'Address State: ', 'Address Postal Code: ', '',
      'Campaign Source: ', 'Campaign Medium: ', 'Campaign Term: ', 'Campaign Content: ', 'Campaign Campaign: ', '',
      'Notes: ' + notes.join(' | ')
    ];
    return L.join('\n');
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var bot = form.elements.botcheck;
    if (bot && bot.checked) { window.location.href = THANKS_URL; return; }
    if (!form.checkValidity()) { form.reportValidity(); return; }
    var d = {
      first_name: v('first_name'), last_name: v('last_name'), email: v('email'), phone: v('phone'),
      interest: v('interest'), property_address: v('property_address'), message: v('message'),
      page_url: location.href.split('#')[0]
    };
    var label = btn ? btn.textContent : '';
    if (btn) { btn.disabled = true; btn.textContent = 'Sending...'; }
    if (status) status.hidden = true;
    fetch(ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({
        access_key: WEB3FORMS_ACCESS_KEY,
        subject: 'chaparralparkhomes.com Contact: ' + d.first_name + ' ' + d.last_name + ' - ' + d.interest,
        from_name: LEAD_SOURCE,
        replyto: d.email || undefined,
        botcheck: '',
        message: fubBody(d)
      })
    }).then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.success) throw new Error(j.message || 'send failed'); return j; }); })
      .then(function () { window.location.href = THANKS_URL; })
      .catch(function () {
        showError('Sorry, your message could not be sent. Please try again, or call or text 602-885-7752.');
        if (btn) { btn.disabled = false; btn.textContent = label; }
      });
  });
})();
