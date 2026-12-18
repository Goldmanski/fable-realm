# ============================================================
# IMPORTS
# ============================================================

import streamlit as st

from .ai.provider_factory import AIProviderFactory
from .ai.openai_image_provider import OpenAIImageProvider

from .application.ai_service import AIService
from .application.my_stories_service import MyStoriesService
from .infrastructure.project_activity_repository import ProjectActivityRepository
from .application.ai_usage_service import AIUsageService
from .application.blueprint_service import BlueprintService
from .application.coauthor_concept_service import ConceptAIService
from .application.concept_service import ConceptService
from .application.creative_library_service import CreativeLibraryService
from .application.project_creation_service import ProjectCreationService
from .application.story_ai_service import StoryAIService
from .application.story_initialization_service import StoryInitializationService
from .application.story_service import StoryService
from .application.studio_service import StudioService

from .infrastructure.ai_usage_repository import AIUsageRepository
from .infrastructure.blueprint_repository import BlueprintRepository
from .infrastructure.concept_message_repository import ConceptMessageRepository
from .infrastructure.concept_repository import ConceptRepository
from .infrastructure.creative_library_repository import CreativeLibraryRepository
from .infrastructure.digital_ocean_image_storage import DigitalOceanImageStorage
from .infrastructure.story_project_repository import StoryProjectRepository
from .infrastructure.story_repository import StoryRepository


# ============================================================
# CREATE SERVICES
# ============================================================

def create_services():

    # --------------------------------------------------------
    # CREATE REPOSITORIES
    # --------------------------------------------------------

    ai_usage_repository = AIUsageRepository()
    blueprint_repository = BlueprintRepository()
    concept_message_repository = ConceptMessageRepository()
    concept_repository = ConceptRepository()
    creative_library_repository = CreativeLibraryRepository()
    story_project_repository = StoryProjectRepository()
    project_activity_repository = ProjectActivityRepository()
    story_repository = StoryRepository()

    # --------------------------------------------------------
    # CREATE BASIC SERVICES
    # --------------------------------------------------------

    story_service = StoryService()
    story_initialization_service = StoryInitializationService()

    ai_usage_service = AIUsageService(
        repository=ai_usage_repository,
    )

    # --------------------------------------------------------
    # CREATE AI SERVICES
    # --------------------------------------------------------

    factory = AIProviderFactory()

    ai_service = AIService(
        provider_factory=factory,
        provider_name="openai",
        api_key=st.secrets["openai"]["api_key"],
    )

    story_ai_service = StoryAIService(
        ai_service=ai_service,
        story_service=story_service,
        ai_usage_service=ai_usage_service,
    )

    concept_ai_service = ConceptAIService(
        ai_service=ai_service,
        ai_usage_service=ai_usage_service,
    )

    # --------------------------------------------------------
    # CREATE CONCEPT AND BLUEPRINT SERVICES
    # --------------------------------------------------------

    concept_service = ConceptService(
        concept_repository=concept_repository,
        concept_message_repository=concept_message_repository,
        story_project_repository=story_project_repository,
        concept_ai_service=concept_ai_service,
        blueprint_repository=blueprint_repository,
    )

    blueprint_service = BlueprintService(
        blueprint_repository=blueprint_repository,
        story_project_repository=story_project_repository,
        story_ai_service=story_ai_service,
    )

    # --------------------------------------------------------
    # CREATE CREATIVE LIBRARY SERVICE
    # --------------------------------------------------------

    creative_library_service = CreativeLibraryService(
        story_service=story_service,
        creative_library_repository=creative_library_repository,
    )

    # --------------------------------------------------------
    # CREATE IMAGE PROVIDER AND STORAGE
    # --------------------------------------------------------

    image_provider = OpenAIImageProvider(
        api_key=st.secrets["openai"]["api_key"],
    )

    image_storage = DigitalOceanImageStorage(
        access_key=st.secrets["spaces"]["access_key"],
        secret_key=st.secrets["spaces"]["secret_key"],
        region=st.secrets["spaces"]["region"],
        bucket_name=st.secrets["spaces"]["bucket_name"],
    )

    # --------------------------------------------------------
    # CREATE PROJECT CREATION SERVICE
    # --------------------------------------------------------

    project_creation_service = ProjectCreationService(
        story_service=story_service,
        concept_service=concept_service,
        story_ai_service=story_ai_service,
        story_initialization_service=story_initialization_service,
        image_provider=image_provider,
        image_storage=image_storage,
        ai_usage_service=ai_usage_service,
        story_repository=story_repository,
        story_project_repository=story_project_repository,
        blueprint_repository=blueprint_repository,
    )

    # --------------------------------------------------------
    # RETURN APPLICATION SERVICES
    # --------------------------------------------------------

    return {
        "project_activity_repository": project_activity_repository,
        "my_stories_service": MyStoriesService(
            story_project_repository, project_activity_repository, blueprint_repository,
            images=image_storage,
        ),
        "studio_service": StudioService(
            creation=project_creation_service,
            blueprints=blueprint_service,
            projects=story_project_repository,
            concepts=concept_service,
            stories=story_repository,
            images=image_storage,
        ),
        "story_origin_service": project_creation_service.origins,
        "story_ai_service": story_ai_service,
        "tars_settings_ai": ai_service,
        "concept_service": concept_service,
        "blueprint_service": blueprint_service,
        "project_creation_service": project_creation_service,
        "creative_library_service": creative_library_service,
        "ai_usage_service": ai_usage_service,
    }


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from unittest.mock import patch

    # --------------------------------------------------------
    # TEST SHARED SERVICES
    # --------------------------------------------------------

    secrets = {
        "openai": {"api_key": "test"},
        "spaces": {
            "access_key": "test", "secret_key": "test",
            "region": "test", "bucket_name": "test",
        },
    }

    # Only check how dependencies are connected. Keep external clients local.
    with patch.object(st, "secrets", secrets), patch("__main__.AIService"), patch(
        "__main__.OpenAIImageProvider"
    ), patch("__main__.DigitalOceanImageStorage"):
        services = create_services()

    creation = services["project_creation_service"]
    assert creation.concept_service is services["concept_service"]
    assert creation.story_ai_service is services["blueprint_service"].story_ai_service
    assert creation.ai_usage_service is services["ai_usage_service"]

    print("SHARED SERVICES PASSED")

    print("\n--- ALL TESTS PASSED ---")
