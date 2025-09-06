import React from 'react';
import { Bus, Route } from 'lucide-react';

const HomePage = () => (
  <div className="min-h-screen flex flex-col items-center justify-center p-4 text-center">
    <Bus className="w-24 h-24 text-primary mb-6" />
    <h2 className="text-h2 md:text-h1 font-bold text-neutral-300 mb-2">Welcome to Campus Transit</h2>
    <p className="text-body md:text-h3 text-neutral-300 max-w-2xl">
      Your all-in-one solution for seamless college bus route management. Track buses in real-time,
      find optimal routes, and stay updated on campus transportation.
    </p>
    <div className="mt-8 flex flex-wrap justify-center gap-4">
      <div className="flex flex-col items-center p-4 bg-white rounded-md shadow-md w-full md:w-1/2 lg:w-1/3">
        <Route className="w-12 h-12 text-success mb-2" />
        <h3 className="font-semibold text-neutral-300">Route Optimization</h3>
        <p className="text-sm text-neutral-300">Find the fastest route to your destination.</p>
      </div>
      <div className="flex flex-col items-center p-4 bg-white rounded-md shadow-md w-full md:w-1/2 lg:w-1/3">
        <Bus className="w-12 h-12 text-yellow-500 mb-2" />
        <h3 className="font-semibold text-neutral-300">Easy Booking</h3>
        <p className="text-sm text-neutral-300">Reserve your seat in advance.</p>
      </div>
    </div>
  </div>
);

export default HomePage;