import React from 'react';
import { User, Clock, List, Star } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import styles from './Profile.module.css'; // New import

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
    <div className={styles.profileContainer}>
      <div className={styles.profileHeader}>
        <h2 className={styles.profileTitle}>User Profile</h2>
        <p className={styles.profileSubtitle}>Manage your account information and view your activity.</p>
      </div>
      
      <div className={styles.profileContent}>
        <div className={styles.profileSidebar}>
          <div className={styles.avatarPlaceholder}>
            <User className="w-16 h-16" /> {/* Keep Lucide icon, size can be adjusted by CSS */}
          </div>
          <h3 className="text-h3 font-bold text-neutral-300">{mockProfile.name}</h3>
          <p className="text-neutral-300">{mockProfile.email}</p>
        </div>
        
        <div className={styles.profileMain}>
          <h4 className={styles.sectionHeading}>Personal Information</h4>
          <div className={styles.formGroup}>
            <label className={styles.label}>Email</label>
            <input type="text" value={mockProfile.email} readOnly className={styles.input} />
          </div>
          <div className={styles.formGroup}>
            <label className={styles.label}>Joined Date</label>
            <input type="text" value={mockProfile.joined} readOnly className={styles.input} />
          </div>
          <div className={styles.formGroup}>
            <label className={styles.label}>User ID</label>
            <input type="text" value={user?.uid || 'mock-user-id'} readOnly className={styles.input} />
          </div>

          <h4 className={styles.sectionHeading}>Your Submissions</h4>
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