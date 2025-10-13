import React from 'react';

const Skeleton = ({ className }) => {
  return (
    <div className={`animate-pulse bg-neutral-200 rounded-md ${className}`} />
  );
};

export default Skeleton;
