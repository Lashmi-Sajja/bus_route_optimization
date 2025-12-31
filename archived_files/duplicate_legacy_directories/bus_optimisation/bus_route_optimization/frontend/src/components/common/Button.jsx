import React from 'react';
import { Loader2 } from 'lucide-react';
import styles from './Button.module.css';

const Button = ({
  children,
  onClick,
  variant = 'primary',
  disabled = false,
  loading = false,
  icon: Icon,
  fullWidth = false,
  ...props
}) => {
  const variantClass = {
    primary: styles['btn-primary'],
    secondary: styles['btn-secondary'],
    icon: styles['btn-icon'],
  };

  const classes = [
    styles.btn,
    variantClass[variant],
    fullWidth ? styles['full-width'] : ''
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <button
      onClick={onClick}
      className={classes}
      disabled={disabled || loading}
      {...props}
    >
      {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
      {Icon && !loading && <Icon className="mr-2 h-5 w-5" />}
      {children}
    </button>
  );
};

export default Button;
