<script setup>
import { ref, onMounted, computed, watch, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { marked } from 'marked';
import { getArticle, updateArticle, regenerateArticle } from '../api';

const route = useRoute();
const router = useRouter();
const projectName = route.params.projectName; // Will be encoded

const loading = ref(true);
const saving = ref(false);
const regenerating = ref(false);
const error = ref(null);
const rawContent = ref('');
const renderedContent = computed(() => marked(rawContent.value));

const editorRef = ref(null);
const previewRef = ref(null);
const showCopySuccess = ref(false);
const toastMessage = ref("Copied to clipboard!");
let isScrolling = false;

// Sync scrolling
const syncScroll = (source, target) => {
  if (isScrolling) return;
  isScrolling = true;
  
  const percentage = source.scrollTop / (source.scrollHeight - source.clientHeight);
  target.scrollTop = percentage * (target.scrollHeight - target.clientHeight);
  
  setTimeout(() => {
    isScrolling = false;
  }, 10);
};

const handleEditorScroll = () => {
  if (editorRef.value && previewRef.value) {
    syncScroll(editorRef.value, previewRef.value);
  }
};

const handlePreviewScroll = () => {
  if (editorRef.value && previewRef.value) {
    syncScroll(previewRef.value, editorRef.value);
  }
};

// Function to fetch article
const fetchArticle = async () => {
  loading.value = true;
  error.value = null;
  try {
    const decodedName = decodeURIComponent(projectName);
    const res = await getArticle(decodedName);
    rawContent.value = res.data.content;
  } catch (err) {
    console.error(err);
    error.value = "Failed to load article. It might not exist yet.";
  } finally {
    loading.value = false;
  }
};

// Function to save article
const saveArticle = async () => {
  if (saving.value) return;
  saving.value = true;
  try {
    const decodedName = decodeURIComponent(projectName);
    await updateArticle(decodedName, rawContent.value);
    toastMessage.value = "Article saved successfully!";
    showCopySuccess.value = true;
    setTimeout(() => {
      showCopySuccess.value = false;
    }, 2000);
  } catch (err) {
    console.error(err);
    toastMessage.value = "Failed to save article.";
    showCopySuccess.value = true;
    setTimeout(() => {
      showCopySuccess.value = false;
    }, 2000);
  } finally {
    saving.value = false;
  }
};

const handleRegenerate = async () => {
  if (regenerating.value) return;
  if (!confirm('Are you sure you want to regenerate the article? This will overwrite the current content.')) return;
  
  regenerating.value = true;
  rawContent.value = ''; // Clear content
  try {
    const decodedName = decodeURIComponent(projectName);
    const res = await regenerateArticle(decodedName);
    rawContent.value = res.data.content;
    toastMessage.value = "Article regenerated successfully!";
    showCopySuccess.value = true;
    setTimeout(() => {
      showCopySuccess.value = false;
    }, 2000);
  } catch (err) {
    console.error(err);
    toastMessage.value = "Failed to regenerate article.";
    showCopySuccess.value = true;
    setTimeout(() => {
      showCopySuccess.value = false;
    }, 2000);
    // Restore content if needed or fetch again
    fetchArticle();
  } finally {
    regenerating.value = false;
  }
};

const copyToClipboard = () => {
  if (!rawContent.value) return;
  navigator.clipboard.writeText(rawContent.value)
    .then(() => {
      toastMessage.value = "Copied to clipboard!";
      showCopySuccess.value = true;
      setTimeout(() => {
        showCopySuccess.value = false;
      }, 2000);
    })
    .catch(err => {
      console.error('Failed to copy: ', err);
    });
};

const goBack = () => {
  router.push('/');
};

const handleKeydown = (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 's') {
    e.preventDefault();
    saveArticle();
  }
};

onMounted(() => {
  if (projectName) {
    fetchArticle();
  }
  window.addEventListener('keydown', handleKeydown);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown);
});
</script>

<template>
  <div class="min-h-screen bg-[#f5f5f7] font-sans text-[#1d1d1f] flex flex-col h-screen">
    <!-- Main Content (Two Columns) -->
    <main class="flex-1 overflow-hidden flex bg-white">
      <!-- Loading State -->
      <div v-if="loading" class="w-full flex justify-center items-center">
        <div class="animate-spin rounded-full h-10 w-10 border-b-2 border-[#1d1d1f]"></div>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="w-full flex flex-col justify-center items-center p-8 text-center">
        <div class="text-red-500 mb-6 bg-red-50 p-4 rounded-full">
          <svg xmlns="http://www.w3.org/2000/svg" class="h-10 w-10 mx-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
        </div>
        <h2 class="text-2xl font-semibold mb-3 text-[#1d1d1f]">Error Loading Article</h2>
        <p class="text-[#86868b] mb-8 max-w-md">{{ error }}</p>
        <button @click="goBack" class="px-6 py-3 bg-[#0071e3] text-white rounded-full hover:bg-[#0077ED] font-medium transition-colors">Go Back</button>
      </div>

      <!-- Split View -->
      <div v-else class="w-full flex h-full">
        <!-- Left Column: Editor -->
        <div class="w-1/2 border-r border-gray-200/50 flex flex-col bg-white relative group">
          <div class="absolute top-0 left-0 right-0 h-10 bg-gradient-to-b from-white to-transparent pointer-events-none z-10"></div>
          <div class="px-6 py-3 bg-white border-b border-gray-100 flex items-center justify-between sticky top-0 z-20">
            <div class="flex items-center gap-3">
              <button @click="goBack" class="p-1.5 hover:bg-gray-100 rounded-md transition-colors text-gray-500 hover:text-[#1d1d1f]" title="Go Back">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M9.707 16.707a1 1 0 01-1.414 0l-6-6a1 1 0 010-1.414l6-6a1 1 0 011.414 1.414L5.414 9H17a1 1 0 110 2H5.414l4.293 4.293a1 1 0 010 1.414z" clip-rule="evenodd" />
                </svg>
              </button>
              <span class="text-[11px] font-bold text-[#86868b] uppercase tracking-widest">Markdown Editor</span>
            </div>
            <button @click="handleRegenerate" :disabled="regenerating" class="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 rounded-md text-xs font-medium text-gray-700 transition-colors flex items-center gap-1.5" title="Regenerate Article">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-3.5 w-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              Regenerate
            </button>
          </div>
          <textarea 
            ref="editorRef"
            @scroll="handleEditorScroll"
            v-model="rawContent" 
            class="flex-1 w-full p-8 resize-none focus:outline-none font-mono text-[15px] leading-relaxed text-[#1d1d1f] selection:bg-[#0071e3]/20"
            placeholder="Write your markdown here..."
          ></textarea>

          <!-- Saving Overlay -->
          <div v-if="saving" class="absolute inset-0 z-50 flex flex-col items-center justify-center bg-white/60 backdrop-blur-[1px] transition-all duration-300">
            <div class="relative flex items-center justify-center">
              <div class="w-10 h-10 rounded-full border-[3px] border-gray-200 border-t-[#0071e3] animate-spin"></div>
            </div>
            <span class="mt-3 text-[13px] font-medium text-[#86868b] tracking-wide">Saving...</span>
          </div>

          <!-- Regenerating Overlay -->
          <div v-if="regenerating" class="absolute inset-0 z-50 flex flex-col items-center justify-center bg-white transition-all duration-300">
            <div class="relative flex items-center justify-center">
              <div class="w-10 h-10 rounded-full border-[3px] border-gray-200 border-t-[#0071e3] animate-spin"></div>
            </div>
            <span class="mt-3 text-[13px] font-medium text-[#86868b] tracking-wide">Regenerating...</span>
          </div>
        </div>

        <!-- Right Column: Preview -->
        <div class="w-1/2 flex flex-col bg-[#fbfbfd] relative group">
          <div class="px-6 py-3 bg-[#fbfbfd]/80 backdrop-blur-sm border-b border-gray-200/50 flex items-center justify-between sticky top-0 z-20">
            <span class="text-[11px] font-bold text-[#86868b] uppercase tracking-widest">Preview</span>
            <button @click="copyToClipboard" class="flex items-center gap-1.5 px-2 py-1.5 hover:bg-gray-100 rounded-md transition-colors text-gray-500 hover:text-[#1d1d1f] text-xs font-medium" title="Copy Markdown">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3" />
              </svg>
              <span>Copy</span>
            </button>
          </div>
          <div 
            ref="previewRef"
            @scroll="handlePreviewScroll"
            class="flex-1 overflow-y-auto p-10 custom-scrollbar"
          >
            <div class="prose prose-lg max-w-none prose-headings:font-bold prose-headings:text-[#1d1d1f] prose-a:text-[#0071e3] prose-img:rounded-2xl prose-img:shadow-lg prose-p:text-[#3a3a3c] prose-strong:text-[#1d1d1f]" v-html="renderedContent"></div>
          </div>
        </div>
      </div>
    </main>
    <!-- Toast Notification -->
    <Transition
      enter-active-class="transition ease-out duration-300"
      enter-from-class="transform opacity-0 translate-y-2"
      enter-to-class="transform opacity-100 translate-y-0"
      leave-active-class="transition ease-in duration-200"
      leave-from-class="transform opacity-100 translate-y-0"
      leave-to-class="transform opacity-0 translate-y-2"
    >
      <div v-if="showCopySuccess" class="fixed bottom-24 right-8 z-50 bg-gray-900/90 backdrop-blur-sm text-white px-4 py-2.5 rounded-xl shadow-xl flex items-center gap-2.5 text-sm font-medium border border-white/10">
        <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor">
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
        </svg>
        {{ toastMessage }}
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 8px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background-color: rgba(0, 0, 0, 0.1);
  border-radius: 4px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background-color: rgba(0, 0, 0, 0.2);
}
</style>
