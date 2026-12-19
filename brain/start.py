
import logging

from brain.core import AIBrain
from brain.memory_manager import MemoryManager
from brain.research import ResearchEngine


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AI.Brain")


def create_brain(generator, search_function):

    logger.info("AI Brain başlatılıyor...")

    # Hafıza
    memory = MemoryManager()
    logger.info("Hafıza sistemi hazır.")

    # İnternet araştırması
    research = ResearchEngine(
        search_function=search_function
    )
    logger.info("Araştırma sistemi hazır.")

    # Ana beyin
    brain = AIBrain(
        generator=generator,
        research_engine=research,
        memory_manager=memory
    )

    logger.info("AI Brain başarıyla başlatıldı.")

    return brain
