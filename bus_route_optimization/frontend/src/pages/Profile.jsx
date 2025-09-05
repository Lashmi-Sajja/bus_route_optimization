import React from 'react';
import { User, Clock, List, Star } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const Profile = () => {
  const { user } = useAuth();

  const mockProfile = {
    name: 'John Doe',
    email: user?.email || 'user@example.com',
    joined: new Date().toLocaleDateString(),
    submissions: [
      'Route Suggestion: Main Campus to Library',
      'Feedback: Bus 45 was on time today!'
    ]
  };

  return (
    <div className="container mx-auto p-4">
      <h2 className="text-h2 font-bold text-neutral-300 mb-6">User Profile</h2>
      
      <div className="bg-white p-8 rounded-md shadow-md max-w-lg mx-auto">
        <div className="flex items-center space-x-4 mb-6">
          <User className="w-16 h-16 text-primary p-3 bg-primary/10 rounded-full" />
          <div>
            <h3 className="text-h3 font-bold text-neutral-300">{mockProfile.name}</h3>
            <p className="text-neutral-300">{mockProfile.email}</p>
          </div>
        </div>
        
        <div className="space-y-4">
          <p className="flex items-center space-x-2 text-neutral-300">
            <Clock className="w-5 h-5 text-neutral-300" />
            <span>Joined: {mockProfile.joined}</span>
          </p>
          <p className="flex items-center space-x-2 text-neutral-300">
            <List className="w-5 h-5 text-neutral-300" />
            <span>User ID: {user?.uid || 'mock-user-id'}</span>
          </p>
          
          <h4 className="font-semibold text-lg mt-6 border-t pt-4">Your Submissions</h4>
          <ul className="space-y-2">
            {mockProfile.submissions.map((submission, index) => (
              <li key={index} className="text-neutral-300 flex items-center space-x-2">
                <span>• {submission}</span>
                {submission.includes('Feedback') && (
                  <Star className="inline w-4 h-4 text-yellow-400 fill-yellow-400" />
                )}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default Profile;