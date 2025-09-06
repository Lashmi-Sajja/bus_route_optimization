import React from 'react';
import Header from './Header';
import Footer from './Footer';

const Layout = ({ children }) => (
  <div className="min-h-screen bg-primary-900 text-white flex flex-col">
    <Header />
    <main className="flex-grow flex flex-col items-center justify-center">
      {children}
    </main>
    <Footer />
  </div>
);

export default Layout;
