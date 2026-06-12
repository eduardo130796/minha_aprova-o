// Derives computed fields from raw API data
export function adaptEdital(raw = []) {
  // Ensure we are dealing with an array
  const subjectsData = Array.isArray(raw) ? raw : [];

  const subjects = subjectsData.map(s => {
    const topics = s.topics || [];
    const topicCount = topics.length || 0;

    // Calculate internal metrics from topics
    const totalMastery = topics.reduce((acc, t) => acc + (t.mastery_score || 0), 0);
    const totalRetention = topics.reduce((acc, t) => acc + (t.retention_score || 0), 0);
    
    const subjectMastery = topicCount > 0 ? (totalMastery / topicCount) : 0;
    const subjectRetention = topicCount > 0 ? (totalRetention / topicCount) : 0;
    
    // Coverage: % of topics that have been studied at least once
    const studiedCount = s.studied_count || 0;
    const subjectCoverage = topicCount > 0 ? (studiedCount / topicCount) * 100 : 0;

    return {
      ...s,
      // Preservation of fields for the UI
      mastery: Math.round(subjectMastery),
      retention: Math.round(subjectRetention),
      coverage: Math.round(subjectCoverage),
      progress: s.progress || 0, // Backend already calculates this as avg mastery
      
      // UI State Helpers
      strategicLevel: deriveStrategicLevel(s),
      nearDomination: subjectMastery >= 70 && subjectMastery < 90,
      isCritical: subjectMastery < 30 || subjectRetention < 40,
      topicsCount: topicCount,
      dominatedCount: topics.filter(t => t.status === 'dominado').length,
      criticalCount: topics.filter(t => t.status === 'crítico').length,
    };
  });

  const allTopics = subjects.flatMap(s => s.topics || []);
  const totalSubjects = subjects.length;

  // Global aggregate metrics (Hero)
  const avgMastery = totalSubjects > 0 
    ? Math.round(subjects.reduce((acc, s) => acc + s.mastery, 0) / totalSubjects)
    : 0;
    
  const avgRetention = totalSubjects > 0 
    ? Math.round(subjects.reduce((acc, s) => acc + s.retention, 0) / totalSubjects)
    : 0;
    
  const avgCoverage = totalSubjects > 0 
    ? Math.round(subjects.reduce((acc, s) => acc + s.coverage, 0) / totalSubjects)
    : 0;

  // Global counts for Hero
  const dominated = allTopics.filter(t => t.status === 'dominado').length;
  const critical = allTopics.filter(t => t.status === 'crítico').length;
  const notStarted = allTopics.filter(t => t.status === 'não iniciado').length;
  const inProgress = allTopics.filter(t => ['em andamento', 'revisando'].includes(t.status)).length;

  return {
    subjects,
    hero: {
      coverage: avgCoverage,
      mastery: avgMastery,
      retention: avgRetention,
      totalSubjects,
      totalTopics: allTopics.length,
      dominated,
      critical,
      notStarted,
      inProgress,
    },
  };
}

function deriveStrategicLevel(subject) {
  const topics = subject.topics || [];
  if (topics.length === 0) return 'complementar';

  const avgPriority = topics.reduce((s, t) => s + (t.strategic_priority || 0), 0) / topics.length;
  
  if (avgPriority >= 85) return 'essencial';
  if (avgPriority >= 70) return 'importante';
  return 'complementar';
}

export function applyFilter(subjects, filter) {
  if (!filter || filter === 'all') return subjects;

  const topicMatch = (t) => {
    if (filter === 'critical')    return t.status === 'crítico';
    if (filter === 'low_retention') return (t.retention_score || 0) < 50 && t.status !== 'não iniciado';
    if (filter === 'high_priority') return (t.strategic_priority || 0) >= 85;
    if (filter === 'not_started')  return t.status === 'não iniciado';
    if (filter === 'dominated')   return t.status === 'dominado';
    return true;
  };

  return subjects
    .map(s => ({ 
      ...s, 
      topics: (s.topics || []).filter(topicMatch) 
    }))
    .filter(s => s.topics.length > 0);
}