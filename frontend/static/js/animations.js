/**
 * Animation Utilities
 * Reusable animation functions for UI transitions
 */

/**
 * Animate element fade up entrance
 * @param {Element} element Element to animate
 * @param {number} delay Optional delay in ms
 */
function animateFadeUp(element, delay = 0) {
    if (!element) return;

    setTimeout(() => {
        element.classList.add('fade-up');
        setTimeout(() => element.classList.add('show'), 50);
    }, delay);
}

/**
 * Animate confidence bar fill
 * @param {Element} barElement Progress bar element
 * @param {number} targetPercent Target percentage (0-100)
 * @param {number} duration Animation duration in ms
 */
function animateConfidenceBar(barElement, targetPercent, duration = 800) {
    if (!barElement) return;

    const startPercent = 0;
    const startTime = Date.now();

    function update() {
        const elapsed = Date.now() - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const currentPercent = startPercent + (targetPercent - startPercent) * progress;

        barElement.style.width = currentPercent + '%';

        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }

    update();
}

/**
 * Animate a sequence of story line elements
 * @param {Element} containerElement Container with story elements
 * @param {number} staggerDelay Delay between each element in ms
 */
function animateStoryLine(containerElement, staggerDelay = 200) {
    if (!containerElement) return;

    const elements = containerElement.querySelectorAll('.story-box, .card-dark');

    elements.forEach((el, index) => {
        setTimeout(() => {
            el.classList.add('fade-step');
            setTimeout(() => el.classList.add('show'), 50);
        }, index * staggerDelay);
    });
}

/**
 * Slide panel in from right
 * @param {Element} element Panel element
 * @param {number} duration Animation duration in ms
 */
function slideInPanel(element, duration = 500) {
    if (!element) return;

    element.style.opacity = '0';
    element.style.transform = 'translateX(100%)';

    // Trigger reflow to start animation
    element.offsetHeight;

    element.style.transition = `all ${duration}ms ease-out`;
    element.style.opacity = '1';
    element.style.transform = 'translateX(0)';
}

/**
 * Resize textarea with smooth animation
 * @param {Element} textarea Textarea element
 * @param {object} options Animation options
 */
function animateTextareaResize(textarea, options = {}) {
    const {
        maxHeight = 200,
        duration = 300
    } = options;

    if (!textarea) return;

    const originalHeight = textarea.offsetHeight;
    const originalWidth = textarea.offsetWidth;

    textarea.style.transition = `all ${duration}ms ease-out`;
    textarea.style.height = '100px';
    textarea.style.width = '50%';
}

/**
 * Pulse animation for emphasis
 * @param {Element} element Element to pulse
 * @param {number} count Number of pulses
 */
function pulseElement(element, count = 2) {
    if (!element) return;

    let pulses = 0;

    function pulse() {
        element.style.transform = 'scale(1.05)';

        setTimeout(() => {
            element.style.transform = 'scale(1)';
            pulses++;

            if (pulses < count) {
                setTimeout(pulse, 100);
            }
        }, 100);
    }

    element.style.transition = 'transform 0.1s ease-in-out';
    pulse();
}

/**
 * Fade out and remove element
 * @param {Element} element Element to fade out
 * @param {number} duration Animation duration in ms
 */
function fadeOutElement(element, duration = 300) {
    if (!element) return;

    element.style.transition = `opacity ${duration}ms ease-out`;
    element.style.opacity = '0';

    setTimeout(() => {
        if (element.parentNode) {
            element.parentNode.removeChild(element);
        }
    }, duration);
}

/**
 * Show loading spinner
 * @param {Element} container Container element
 */
function showLoadingSpinner(container) {
    if (!container) return;

    const spinner = document.createElement('div');
    spinner.className = 'spinner-border text-primary';
    spinner.innerHTML = '<span class="sr-only">Loading...</span>';
    container.appendChild(spinner);
}

/**
 * Clear animations from element
 * @param {Element} element Element to clear
 */
function clearAnimations(element) {
    if (!element) return;

    element.classList.remove('fade-up', 'fade-step', 'story-line', 'show');
    element.style.transition = '';
    element.style.transform = '';
    element.style.opacity = '';
}
