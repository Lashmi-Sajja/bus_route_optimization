import React from 'react';

const Footer = () => (
  <footer className="bg-gray-800 text-white py-6 mt-8">
    <div className="container mx-auto text-center text-sm text-gray-400">
      <p>&copy; {new Date().getFullYear()} Campus Transit. All rights reserved.</p>
    </div>
  </footer>
);

export default Footer;