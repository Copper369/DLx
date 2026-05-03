/**
 * Advanced UI Animations and Interactions
 */

// Smooth scroll with easing
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
  anchor.addEventListener('click', function (e) {
    e.preventDefault();
    const target = document.querySelector(this.getAttribute('href'));
    if (target) {
      target.scrollIntoView({
        behavior: 'smooth',
        block: 'start'
      });
    }
  });
});

// Intersection Observer for scroll animations
const observerOptions = {
  threshold: 0.1,
  rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      
      // Add stagger effect for children
      const children = entry.target.querySelectorAll('.stagger-child');
      children.forEach((child, index) => {
        setTimeout(() => {
          child.classList.add('visible');
        }, index * 100);
      });
    }
  });
}, observerOptions);

// Observe all reveal elements
document.querySelectorAll('.reveal').forEach(el => observer.observe(el));

// Ripple effect on buttons
function createRipple(event) {
  const button = event.currentTarget;
  const ripple = document.createElement('span');
  const rect = button.getBoundingClientRect();
  const size = Math.max(rect.width, rect.height);
  const x = event.clientX - rect.left - size / 2;
  const y = event.clientY - rect.top - size / 2;

  ripple.style.width = ripple.style.height = size + 'px';
  ripple.style.left = x + 'px';
  ripple.style.top = y + 'px';
  ripple.classList.add('ripple');

  button.appendChild(ripple);

  setTimeout(() => {
    ripple.remove();
  }, 1000);
}

document.querySelectorAll('.btn, .exp-card').forEach(button => {
  button.addEventListener('click', createRipple);
});

// Parallax effect for hero section
window.addEventListener('scroll', () => {
  const scrolled = window.pageYOffset;
  const hero = document.querySelector('.hero');
  
  if (hero) {
    hero.style.transform = `translateY(${scrolled * 0.5}px)`;
    hero.style.opacity = 1 - scrolled / 600;
  }
});

// Mouse trail effect
class MouseTrail {
  constructor() {
    this.particles = [];
    this.maxParticles = 20;
    this.canvas = document.createElement('canvas');
    this.ctx = this.canvas.getContext('2d');
    this.canvas.style.position = 'fixed';
    this.canvas.style.top = '0';
    this.canvas.style.left = '0';
    this.canvas.style.pointerEvents = 'none';
    this.canvas.style.zIndex = '9999';
    document.body.appendChild(this.canvas);
    
    this.resize();
    window.addEventListener('resize', () => this.resize());
    window.addEventListener('mousemove', (e) => this.addParticle(e));
    
    this.animate();
  }

  resize() {
    this.canvas.width = window.innerWidth;
    this.canvas.height = window.innerHeight;
  }

  addParticle(e) {
    if (this.particles.length >= this.maxParticles) {
      this.particles.shift();
    }

    this.particles.push({
      x: e.clientX,
      y: e.clientY,
      size: Math.random() * 3 + 1,
      life: 1,
      color: ['#00ffff', '#ff00ff', '#ffff00'][Math.floor(Math.random() * 3)]
    });
  }

  animate() {
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

    this.particles.forEach((particle, index) => {
      particle.life -= 0.02;
      particle.size *= 0.95;

      if (particle.life <= 0) {
        this.particles.splice(index, 1);
        return;
      }

      this.ctx.beginPath();
      this.ctx.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
      this.ctx.fillStyle = particle.color;
      this.ctx.globalAlpha = particle.life * 0.5;
      this.ctx.fill();
    });

    this.ctx.globalAlpha = 1;
    requestAnimationFrame(() => this.animate());
  }
}

// Initialize mouse trail (optional - can be enabled/disabled)
// new MouseTrail();

// Card tilt effect
document.querySelectorAll('.exp-card, .arch-card').forEach(card => {
  card.addEventListener('mousemove', (e) => {
    const rect = card.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    
    const centerX = rect.width / 2;
    const centerY = rect.height / 2;
    
    const rotateX = (y - centerY) / 10;
    const rotateY = (centerX - x) / 10;
    
    card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-10px) scale(1.02)`;
  });
  
  card.addEventListener('mouseleave', () => {
    card.style.transform = '';
  });
});

// Typing effect for hero text
function typeWriter(element, text, speed = 50) {
  let i = 0;
  element.innerHTML = '';
  
  function type() {
    if (i < text.length) {
      element.innerHTML += text.charAt(i);
      i++;
      setTimeout(type, speed);
    }
  }
  
  type();
}

// Number counter animation
function animateCounter(element, target, duration = 2000) {
  const start = 0;
  const increment = target / (duration / 16);
  let current = start;
  
  const timer = setInterval(() => {
    current += increment;
    if (current >= target) {
      element.textContent = target;
      clearInterval(timer);
    } else {
      element.textContent = Math.floor(current);
    }
  }, 16);
}

// Animate stats when they come into view
const statsObserver = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      const statNum = entry.target.querySelector('.stat-num');
      if (statNum && !statNum.classList.contains('animated')) {
        statNum.classList.add('animated');
        const target = parseInt(statNum.textContent) || 0;
        if (!isNaN(target)) {
          animateCounter(statNum, target);
        }
      }
    }
  });
}, { threshold: 0.5 });

document.querySelectorAll('.stat').forEach(stat => statsObserver.observe(stat));

// Glitch effect on hover
function glitchEffect(element) {
  const original = element.textContent;
  const chars = '!<>-_\\/[]{}—=+*^?#________';
  let iterations = 0;
  
  const interval = setInterval(() => {
    element.textContent = original
      .split('')
      .map((char, index) => {
        if (index < iterations) {
          return original[index];
        }
        return chars[Math.floor(Math.random() * chars.length)];
      })
      .join('');
    
    iterations += 1/3;
    
    if (iterations >= original.length) {
      clearInterval(interval);
      element.textContent = original;
    }
  }, 30);
}

// Apply glitch effect to experiment titles on hover
document.querySelectorAll('.exp-card h3').forEach(title => {
  title.addEventListener('mouseenter', () => glitchEffect(title));
});

// Loading animation
function showLoading(element) {
  element.innerHTML = `
    <div style="text-align:center;padding:40px;">
      <div class="spinner"></div>
      <div style="margin-top:16px;color:#888;">Processing...</div>
    </div>
  `;
}

// Success animation
function showSuccess(element, message) {
  element.innerHTML = `
    <div style="text-align:center;padding:40px;animation:slideIn 0.5s ease;">
      <div style="font-size:64px;margin-bottom:16px;">✓</div>
      <div style="font-size:18px;color:#00ffff;">${message}</div>
    </div>
  `;
}

// Export functions for use in other scripts
window.DLAnimations = {
  typeWriter,
  animateCounter,
  glitchEffect,
  showLoading,
  showSuccess,
  createRipple
};

console.log('🎨 DL Lab Animations Loaded');
