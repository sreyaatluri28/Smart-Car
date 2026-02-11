import React from 'react';

const CarAnimation = () => (
  <div style={{ width: '100%', display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 120 }}>
    <svg width="180" height="80" viewBox="0 0 180 80" fill="none" xmlns="http://www.w3.org/2000/svg">
      <g>
        <rect x="30" y="40" width="120" height="25" rx="12" fill="#667eea" />
        <rect x="50" y="25" width="80" height="25" rx="10" fill="#a5b4fc" />
        <circle cx="50" cy="70" r="10" fill="#22223b" stroke="#fff" strokeWidth="3" />
        <circle cx="130" cy="70" r="10" fill="#22223b" stroke="#fff" strokeWidth="3" />
        <ellipse cx="90" cy="55" rx="60" ry="8" fill="#e0e7ff" opacity="0.3">
          <animate attributeName="cx" values="90;120;90;60;90" dur="2s" repeatCount="indefinite" />
        </ellipse>
        <g>
          <animateTransform attributeName="transform" type="translate" values="0 0; 10 0; 0 0; -10 0; 0 0" dur="2s" repeatCount="indefinite" />
        </g>
      </g>
    </svg>
  </div>
);

export default CarAnimation;
