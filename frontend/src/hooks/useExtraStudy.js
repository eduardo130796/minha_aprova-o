import { useState } from 'react';
import { studyService } from '../services/studyService';

export function useExtraStudy() {
  const [isOpen, setIsOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [savedOk, setSavedOk] = useState(false);

  const open = () => { setSavedOk(false); setIsOpen(true); };
  const close = () => setIsOpen(false);

  const save = async (payload) => {
    setIsSaving(true);
    try {
      await studyService.registerExtraStudy(payload);
      setSavedOk(true);
      setTimeout(() => setIsOpen(false), 1200);
    } finally {
      setIsSaving(false);
    }
  };

  return { isOpen, open, close, save, isSaving, savedOk };
}