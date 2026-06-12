import { useQuery } from '@tanstack/react-query';
import { editalService } from '../services/editalService';
import { adaptEdital } from '../adapters/editalAdapter';

export function useEdital() {
  const { data: raw, isLoading, error } = useQuery({
    queryKey: ['edital-overview'],
    queryFn: () => editalService.getEditalOverview(),
    staleTime: 1000 * 60 * 5,
    refetchOnWindowFocus: false,
  });

  const subjectsData = Array.isArray(raw)
    ? raw
    : raw?.data || [];

  const adapted = adaptEdital(subjectsData);

  return {
    subjects: adapted?.subjects || [],
    hero: adapted?.hero || null,
    isLoading,
    error,
  };
}