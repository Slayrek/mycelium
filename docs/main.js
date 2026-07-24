const starContainer = document.getElementById('star-container');

function createShootingStar() {
  const star = document.createElement('div');
  star.classList.add('shooting-star');
  
  // Random starting position (top half of screen)
  const startX = Math.random() * window.innerWidth + 300; 
  const startY = Math.random() * (window.innerHeight / 2) - 100;
  
  star.style.left = `${startX}px`;
  star.style.top = `${startY}px`;
  
  // Random duration between 0.8s and 1.5s
  const duration = Math.random() * 0.7 + 0.8;
  star.style.animationDuration = `${duration}s`;
  
  starContainer.appendChild(star);
  
  // Remove element after animation
  setTimeout(() => {
    star.remove();
  }, duration * 1000);
}

// Randomly spawn stars every 3-8 seconds
function scheduleNextStar() {
  const nextSpawnTime = Math.random() * 5000 + 3000;
  setTimeout(() => {
    createShootingStar();
    scheduleNextStar();
  }, nextSpawnTime);
}

// Initial spawn
setTimeout(createShootingStar, 1500);
scheduleNextStar();
