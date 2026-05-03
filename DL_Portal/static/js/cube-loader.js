/**
 * Hamster Wheel Loader
 * Replaces the old 3D cube loader.
 */

class CubeLoader {
  constructor() {
    this._create();
  }

  _create() {
    const overlay = document.createElement('div');
    overlay.className = 'cube-loader-overlay hidden';
    overlay.id = 'cubeLoader';

    // Hamster wheel markup
    overlay.innerHTML = `
      <div aria-label="Hamster running in a wheel" role="img" class="wheel-and-hamster">
        <div class="wheel"></div>
        <div class="hamster">
          <div class="hamster__body">
            <div class="hamster__head">
              <div class="hamster__ear"></div>
              <div class="hamster__eye"></div>
              <div class="hamster__nose"></div>
            </div>
            <div class="hamster__limb hamster__limb--fr"></div>
            <div class="hamster__limb hamster__limb--fl"></div>
            <div class="hamster__limb hamster__limb--br"></div>
            <div class="hamster__limb hamster__limb--bl"></div>
            <div class="hamster__tail"></div>
          </div>
        </div>
        <div class="spoke"></div>
      </div>
      <div class="loader-text" id="loaderText">Loading Model...</div>
      <div class="loader-subtext" id="loaderSubtext">First request may take a few seconds</div>
    `;

    document.body.appendChild(overlay);
  }

  show(message = 'Loading Model...', submessage = 'First request may take a few seconds') {
    const loader = document.getElementById('cubeLoader');
    if (!loader) return;
    const t = loader.querySelector('#loaderText');
    const s = loader.querySelector('#loaderSubtext');
    if (t) t.textContent = message;
    if (s) s.textContent = submessage;
    loader.classList.remove('hidden');
  }

  hide() {
    const loader = document.getElementById('cubeLoader');
    if (loader) loader.classList.add('hidden');
  }

  updateMessage(message, submessage = '') {
    const loader = document.getElementById('cubeLoader');
    if (!loader) return;
    const t = loader.querySelector('#loaderText');
    const s = loader.querySelector('#loaderSubtext');
    if (t) t.textContent = message;
    if (s && submessage) s.textContent = submessage;
  }
}

// Init on DOM ready
let cubeLoader;
document.addEventListener('DOMContentLoaded', () => {
  cubeLoader = new CubeLoader();
});

window.CubeLoader         = CubeLoader;
window.showLoader         = (msg, sub) => cubeLoader && cubeLoader.show(msg, sub);
window.hideLoader         = ()         => cubeLoader && cubeLoader.hide();
window.updateLoaderMessage = (msg, sub) => cubeLoader && cubeLoader.updateMessage(msg, sub);
