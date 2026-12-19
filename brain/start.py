
from brain.core import AIBrain
from brain.memory_manager import MemoryManager
from brain.research import ResearchEngine


def create_brain(generator, search_function):
    memory = MemoryManager()

    research = ResearchEngine(
        search_function=search_function
    )

    return AIBrain(
        generator=generator,
        research_engine=research,
        memory_manager=memory
    )
