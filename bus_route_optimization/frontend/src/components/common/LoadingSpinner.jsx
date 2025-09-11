import React from 'react';

const LoadingSpinner = () => (
  <div className="flex items-center justify-center p-4">
    <div className="w-12 h-12 rounded-full animate-spin border-4 border-blue-500 border-t-transparent"></div>
  </div>
);

export default LoadingSpinner;