/**
 * Advanced 3D Particle System with Three.js-like effects
 * Pure Canvas implementation for maximum compatibility
 */

class Particle3D {
  constructor(x, y, z, color) {
    this.x = x;
    this.y = y;
    this.z = z;
    this.vx = (Math.random() - 0.5) * 0.5;
    this.vy = (Math.random() - 0.5) * 0.5;
    this.vz = (Math.random() - 0.5) * 0.5;
    this.color = color;
    this.alpha = Math.random() * 0.5 + 0.3;
    this.radius = Math.random() * 2 + 1;
    this.life = 1;
  }

  update(width, height, depth) {
    this.x += this.vx;
    this.y += this.vy;
    this.z += this.vz;

    // Boundary wrapping
    if (this.x < 0) this.x = width;
    if (this.x > width) this.x = 0;
    if (this.y < 0) this.y = height;
    if (this.y > height) this.y = 0;
    if (this.z < 0) this.z = depth;
    if (this.z > depth) this.z = 0;
  }

  project(width, height, fov) {
    const scale = fov / (fov + this.z);
    return {
      x: this.x * scale + width / 2,
      y: this.y * scale + height / 2,
      scale: scale,
      radius: this.radius * scale
    };
  }
}

class ParticleSystem3D {
  constructor(canvasId, particleCount = 60) {
    this.canvas = document.getElementById(canvasId);
    this.ctx = this.canvas.getContext('2d');
    this.particles = [];
    this.particleCount = particleCount;
    this.mouse = { x: 0, y: 0, z: 0 };
    this.fov = 500;
    this.depth = 1000;
    
    this.colors = [
      '#00ffff', // cyan
      '#ff00ff', // magenta
      '#ffff00', // yellow
      '#00ff88', // green-cyan
      '#ff6b6b', // red
      '#a855f7', // purple
      '#38bdf8'  // blue
    ];

    this.init();
    this.setupEventListeners();
    this.animate();
  }

  init() {
    this.resize();
    
    // Create particles in 3D space
    for (let i = 0; i < this.particleCount; i++) {
      const x = (Math.random() - 0.5) * this.canvas.width;
      const y = (Math.random() - 0.5) * this.canvas.height;
      const z = Math.random() * this.depth;
      const color = this.colors[Math.floor(Math.random() * this.colors.length)];
      this.particles.push(new Particle3D(x, y, z, color));
    }
  }

  resize() {
    this.canvas.width = window.innerWidth;
    this.canvas.height = window.innerHeight;
  }

  setupEventListeners() {
    window.addEventListener('resize', () => this.resize());
    
    window.addEventListener('mousemove', (e) => {
      this.mouse.x = e.clientX - this.canvas.width / 2;
      this.mouse.y = e.clientY - this.canvas.height / 2;
    });

    // Parallax effect on scroll
    window.addEventListener('scroll', () => {
      this.mouse.z = window.scrollY * 0.5;
    });
  }

  drawConnections() {
    const projected = this.particles.map(p => ({
      particle: p,
      pos: p.project(this.canvas.width, this.canvas.height, this.fov)
    }));

    // Draw connections between nearby particles
    for (let i = 0; i < projected.length; i++) {
      for (let j = i + 1; j < projected.length; j++) {
        const p1 = projected[i];
        const p2 = projected[j];
        
        const dx = p1.particle.x - p2.particle.x;
        const dy = p1.particle.y - p2.particle.y;
        const dz = p1.particle.z - p2.particle.z;
        const distance = Math.sqrt(dx * dx + dy * dy + dz * dz);

        if (distance < 150) {
          const opacity = (1 - distance / 150) * 0.15;
          this.ctx.beginPath();
          this.ctx.strokeStyle = `rgba(0, 255, 255, ${opacity})`;
          this.ctx.lineWidth = 0.5;
          this.ctx.moveTo(p1.pos.x, p1.pos.y);
          this.ctx.lineTo(p2.pos.x, p2.pos.y);
          this.ctx.stroke();
        }
      }
    }

    // Draw mouse connections
    projected.forEach(({ particle, pos }) => {
      const dx = particle.x - this.mouse.x;
      const dy = particle.y - this.mouse.y;
      const distance = Math.sqrt(dx * dx + dy * dy);

      if (distance < 200) {
        const opacity = (1 - distance / 200) * 0.3;
        this.ctx.beginPath();
        this.ctx.strokeStyle = `rgba(255, 0, 255, ${opacity})`;
        this.ctx.lineWidth = 1;
        this.ctx.moveTo(pos.x, pos.y);
        this.ctx.lineTo(this.canvas.width / 2 + this.mouse.x, this.canvas.height / 2 + this.mouse.y);
        this.ctx.stroke();
      }
    });
  }

  drawParticles() {
    this.particles.forEach(particle => {
      const projected = particle.project(this.canvas.width, this.canvas.height, this.fov);
      
      // Draw particle with glow effect
      this.ctx.beginPath();
      this.ctx.arc(projected.x, projected.y, projected.radius, 0, Math.PI * 2);
      
      // Glow
      const gradient = this.ctx.createRadialGradient(
        projected.x, projected.y, 0,
        projected.x, projected.y, projected.radius * 3
      );
      gradient.addColorStop(0, particle.color);
      gradient.addColorStop(0.5, particle.color + '80');
      gradient.addColorStop(1, particle.color + '00');
      
      this.ctx.fillStyle = gradient;
      this.ctx.globalAlpha = particle.alpha * projected.scale;
      this.ctx.fill();
      
      // Core
      this.ctx.fillStyle = particle.color;
      this.ctx.globalAlpha = particle.alpha;
      this.ctx.fill();
      
      this.ctx.globalAlpha = 1;
    });
  }

  animate() {
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    
    // Update particles
    this.particles.forEach(particle => {
      particle.update(this.canvas.width, this.canvas.height, this.depth);
    });

    // Draw connections first (behind particles)
    this.drawConnections();
    
    // Draw particles
    this.drawParticles();

    requestAnimationFrame(() => this.animate());
  }
}

// Auto-initialize if canvas exists
document.addEventListener('DOMContentLoaded', () => {
  const canvas = document.getElementById('bg');
  if (canvas) {
    // Reduce particle count for better performance
    const isMobile = window.innerWidth < 768;
    const particleCount = isMobile ? 30 : 60;
    new ParticleSystem3D('bg', particleCount);
  }
});

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
  module.exports = ParticleSystem3D;
}
