<script setup lang="ts">
import { ref } from "vue";
import Sidebar from "./components/Sidebar.vue";
import ChatView from "./views/ChatView.vue";
import MultimodalView from "./views/MultimodalView.vue";
import AsrView from "./views/AsrView.vue";
import TtsView from "./views/TtsView.vue";
import VoiceCloneView from "./views/VoiceCloneView.vue";
import VoiceDesignView from "./views/VoiceDesignView.vue";
import SettingsView from "./views/SettingsView.vue";

const currentView = ref("chat");
const sidebarCollapsed = ref(false);
</script>

<template>
  <div class="flex h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
    <Sidebar
      :current-view="currentView"
      :collapsed="sidebarCollapsed"
      @update:view="currentView = $event"
      @toggle-collapse="sidebarCollapsed = !sidebarCollapsed"
    />
    <main class="flex-1 overflow-hidden">
      <KeepAlive>
        <ChatView v-if="currentView === 'chat'" />
        <MultimodalView v-else-if="currentView === 'multimodal'" />
        <AsrView v-else-if="currentView === 'asr'" />
        <TtsView v-else-if="currentView === 'tts'" />
        <VoiceCloneView v-else-if="currentView === 'voiceclone'" />
        <VoiceDesignView v-else-if="currentView === 'voicedesign'" />
        <SettingsView v-else-if="currentView === 'settings'" />
      </KeepAlive>
    </main>
  </div>
</template>

<style>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>