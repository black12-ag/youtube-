// Map YouTube Analytics metric names to human-readable labels
export const METRIC_LABELS = {
  views: 'Views',
  estimatedMinutesWatched: 'Watch Time (minutes)',
  impressions: 'Impressions',
  impressionClickThroughRate: 'Click-Through Rate',
  likes: 'Likes',
};

export function labelFor(metricName) {
  return METRIC_LABELS[metricName] || metricName;
}

// Example usage:
// import {labelFor} from './metrics_map.js';
// console.log(labelFor('impressionClickThroughRate'));
