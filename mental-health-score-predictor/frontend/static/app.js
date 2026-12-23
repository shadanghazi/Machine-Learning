const form = document.querySelector('#questions');
const panels = [...form.querySelectorAll('section')];
const steps = document.querySelectorAll('.steps li');
const submit = form.querySelector('button[type="submit"]');
const back = document.querySelector('#back');
const requestError = document.querySelector('#request-error');
const result = document.querySelector('#result');
const score = document.querySelector('#score');
const resetDialog = document.querySelector('#reset');
let current = 0;

// VS Code Live Server serves static files only. Keep other deployments same-origin.
const isLoopback = ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname);
if (isLoopback && location.port === '5500') {
  form.action = 'http://127.0.0.1:8000/predict';
}

function warnBeforeLeaving(event) {
  event.preventDefault();
  event.returnValue = true;
}

form.addEventListener('input', () => window.addEventListener('beforeunload', warnBeforeLeaving));

for (const button of document.querySelectorAll('[data-dialog]')) {
  button.addEventListener('click', () => {
    document.getElementById(button.dataset.dialog).showModal();
  });
}

function showStep(index) {
  current = index;
  const finished = index === panels.length;
  form.hidden = finished;
  result.hidden = !finished;
  panels.forEach((panel, i) => {
    panel.hidden = i !== index;
    steps[i].classList.toggle('complete', i < index);
    if (i === index) {
      steps[i].setAttribute('aria-current', 'step');
    } else {
      steps[i].removeAttribute('aria-current');
    }
  });

  back.hidden = index === 0;
  if (index < panels.length - 1) {
    submit.setAttribute('aria-label', index === 0 ? 'Continue to social media' : 'Continue to lifestyle');
  } else {
    submit.removeAttribute('aria-label');
  }
  submit.querySelector('span').textContent = index === panels.length - 1 ? 'Get my score' : 'Continue';
  requestError.textContent = '';
  const heading = (finished ? result : panels[index]).querySelector('h2');
  document.querySelector('#predictor').scrollIntoView({ block: 'start' });
  heading.focus();
}

back.addEventListener('click', () => showStep(current - 1));
document.querySelector('#edit').addEventListener('click', () => showStep(0));
resetDialog.addEventListener('close', () => {
  if (resetDialog.returnValue === 'clear') {
    resetDialog.returnValue = '';
    form.reset();
    score.value = '';
    showStep(0);
  }
});

// Both gender choices share one message and one validation rule.
function validate(field) {
  const control = field.querySelector('input, select');
  const validity = control.validity;
  let message = '';
  if (validity.badInput) {
    message = 'Enter a number.';
  } else if (validity.valueMissing) {
    if (control.type === 'radio') message = 'Choose a gender.';
    else if (control.tagName === 'SELECT') message = control.options[0].text + '.';
    else if (control.name === 'Age') message = 'Enter your age in years.';
    else if (control.name === 'Daily_Unlocks') message = 'Enter your daily unlock count.';
    else message = 'Enter the number of hours.';
  } else if (validity.rangeUnderflow || validity.rangeOverflow) {
    message = control.max
      ? `Enter a number from ${control.min} to ${control.max}.`
      : 'Enter zero or a positive number.';
  } else if (validity.stepMismatch) {
    message = 'Enter a whole number.';
  }

  const error = field.querySelector('.error');
  error.textContent = message;
  for (const input of field.querySelectorAll('input, select')) {
    input.setAttribute('aria-invalid', String(Boolean(message)));
  }
  return !message;
}

for (const field of form.querySelectorAll('.field')) {
  const controls = field.querySelectorAll('input, select');
  const error = document.createElement('p');
  error.className = 'error';
  error.id = controls[0].name + '-error';
  error.setAttribute('aria-live', 'polite');
  field.append(error);
  for (const control of controls) {
    control.setAttribute('aria-describedby', error.id);
    // Recheck on input after submission so blur cannot move the next tap target.
    control.addEventListener('input', () => {
      if (error.textContent) validate(field);
      requestError.textContent = '';
    });
  }
}

async function predict() {
  const data = Object.fromEntries(new FormData(form));
  for (const input of form.querySelectorAll('[type="number"]')) {
    data[input.name] = input.valueAsNumber;
  }

  requestError.textContent = '';
  submit.querySelector('span').textContent = 'Calculating…';
  submit.disabled = true;
  back.disabled = true;
  const panel = panels[current];
  panel.inert = true;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 20000);
  try {
    const response = await fetch(form.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
      signal: controller.signal,
    });
    if (response.status === 422) {
      requestError.textContent = 'Check your answers and try again. The server couldn’t accept these values.';
      return;
    }
    if (response.status === 404 || response.status === 405) {
      requestError.textContent = 'This server doesn’t support predictions. Open the app through FastAPI and try again.';
      return;
    }
    if (!response.ok) {
      requestError.textContent = `The prediction server returned HTTP ${response.status}. Try again in a moment.`;
      return;
    }
    const { predicted_mental_health_score: value } = await response.json();
    if (!Number.isFinite(value)) {
      requestError.textContent = 'The server returned an invalid score. Please try again.';
      return;
    }

    score.value = value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    document.querySelector('#age-note').hidden = data.Age >= 18 && data.Age <= 24;
    window.removeEventListener('beforeunload', warnBeforeLeaving);
    showStep(panels.length);
  } catch (error) {
    if (controller.signal.aborted) {
      requestError.textContent = 'The prediction took too long. Please try again.';
    } else if (error instanceof SyntaxError) {
      requestError.textContent = 'The server returned an unexpected response. Check that the app is connected to FastAPI.';
    } else if (isLoopback) {
      requestError.textContent = `Can’t reach FastAPI at ${new URL(form.action).origin}. Start the server and try again.`;
    } else {
      requestError.textContent = 'Can’t reach the prediction server. Check your connection and try again.';
    }
  } finally {
    clearTimeout(timeout);
    panel.inert = false;
    submit.disabled = false;
    back.disabled = false;
    submit.querySelector('span').textContent = 'Get my score';
    if (requestError.textContent) submit.focus();
  }
}

form.addEventListener('submit', event => {
  event.preventDefault();
  if (submit.disabled) return;
  const fields = [...panels[current].querySelectorAll('.field')];
  const invalid = fields.filter(field => !validate(field));
  if (invalid.length) {
    invalid[0].querySelector('input, select').focus();
  } else if (current < panels.length - 1) {
    showStep(current + 1);
  } else {
    predict();
  }
});

form.hidden = false;
