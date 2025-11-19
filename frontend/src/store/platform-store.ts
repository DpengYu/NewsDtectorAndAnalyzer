import { create } from 'zustand';
import { PlatformSource, PlatformSourceCreate } from '@/types';
import { apiClient } from '@/lib/api';

interface PlatformStore {
  platforms: PlatformSource[];
  isLoading: boolean;
  error: string | null;
  fetchPlatforms: () => Promise<void>;
  createPlatform: (data: PlatformSourceCreate) => Promise<void>;
  updatePlatform: (id: number, data: Partial<PlatformSourceCreate>) => Promise<void>;
  deletePlatform: (id: number) => Promise<void>;
  togglePlatform: (id: number) => Promise<void>;
}

export const usePlatformStore = create<PlatformStore>((set, get) => ({
  platforms: [],
  isLoading: false,
  error: null,

  fetchPlatforms: async () => {
    set({ isLoading: true, error: null });
    try {
      const platforms = await apiClient.getPlatforms();
      set({ platforms, isLoading: false });
    } catch (error) {
      set({
        error: error instanceof Error ? error.message : 'Failed to fetch platforms',
        isLoading: false,
      });
    }
  },

  createPlatform: async (data: PlatformSourceCreate) => {
    set({ isLoading: true, error: null });
    try {
      const newPlatform = await apiClient.createPlatform(data);
      set(state => ({
        platforms: [...state.platforms, newPlatform],
        isLoading: false,
      }));
    } catch (error) {
      set({
        error: error instanceof Error ? error.message : 'Failed to create platform',
        isLoading: false,
      });
      throw error;
    }
  },

  updatePlatform: async (id: number, data: Partial<PlatformSourceCreate>) => {
    set({ isLoading: true, error: null });
    try {
      const updatedPlatform = await apiClient.updatePlatform(id, data);
      set(state => ({
        platforms: state.platforms.map(platform =>
          platform.id === id ? updatedPlatform : platform
        ),
        isLoading: false,
      }));
    } catch (error) {
      set({
        error: error instanceof Error ? error.message : 'Failed to update platform',
        isLoading: false,
      });
      throw error;
    }
  },

  deletePlatform: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      await apiClient.deletePlatform(id);
      set(state => ({
        platforms: state.platforms.filter(platform => platform.id !== id),
        isLoading: false,
      }));
    } catch (error) {
      set({
        error: error instanceof Error ? error.message : 'Failed to delete platform',
        isLoading: false,
      });
      throw error;
    }
  },

  togglePlatform: async (id: number) => {
    const platform = get().platforms.find(p => p.id === id);
    if (!platform) return;

    try {
      await get().updatePlatform(id, { enabled: !platform.enabled });
    } catch (error) {
      console.error('Failed to toggle platform:', error);
    }
  },
}));