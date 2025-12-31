import React from 'react';
import styles from './SearchBar.module.css';
import { Search } from 'lucide-react';

const SearchBar = ({ onSearch }) => {
  return (
    <div className={styles.searchContainer}>
      <input
        type="text"
        placeholder="Search for routes..."
        className={styles.searchInput}
        onChange={(e) => onSearch(e.target.value)}
      />
      <Search style={{ position: 'absolute', right: '16px', top: '50%', transform: 'translateY(-50%)', color: 'var(--neutral-gray)' }} />
    </div>
  );
};

export default SearchBar;
