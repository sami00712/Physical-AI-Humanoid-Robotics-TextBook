import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import styles from './styles.module.css';
import FloatingChatWidget from './FloatingChatWidget';
const FeatureList = [
  {
    title: 'Introduction to AI & Robotics',
    icon: '🤖',
    description: (
      <>
        Explore the fundamental concepts of Artificial Intelligence and Robotics,
        their historical evolution, and how they combine to create Physical AI.
      </>
    ),
    link: '/docs/introduction-to-ai-robotics',
  },
  {
    title: 'Physical AI Concepts',
    icon: '🧠',
    description: (
      <>
        Learn about Physical AI - intelligent systems that can think and act
        in the physical world, bridging the gap between digital intelligence and physical interaction.
      </>
    ),
    link: '/docs/physical-ai-concepts',
  },
  {
    title: 'Humanoid Robotics',
    icon: '👤',
    description: (
      <>
        Discover the fascinating world of humanoid robots, their design principles,
        challenges, and applications in various industries.
      </>
    ),
    link: '/docs/humanoid-robotics-overview',
  },
];

function Feature({icon, title, description, link}) {
  return (
    <div className={clsx('col col--4')}>
      <div className={styles.featureCard}>
        <div className="text--center">
          <div className={styles.featureIcon}>{icon}</div>
        </div>
        <div className="text--center padding-horiz--md">
          <h3>{title}</h3>
          <p>{description}</p>
          <Link
            className="button button--secondary button--outline button--sm"
            to={link}>
            Read More →
          </Link>
        </div>
      </div>
      
    </div>
  );
}

export default function HomepageFeatures() {
  return (
    <section className={styles.features}>
      <div className="container">
        <div className="row">
          {FeatureList.map((props, idx) => (
            <Feature key={idx} {...props} />
          ))}
        </div>
      </div>
      <FloatingChatWidget />
    </section>
  );
}

