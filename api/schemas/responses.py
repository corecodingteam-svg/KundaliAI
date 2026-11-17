"""Response envelopes: ``{"data": <payload>, "meta": Meta}`` for every JSON endpoint."""

from __future__ import annotations

from pydantic import Field

from api.schemas.account import (
    AccountDeleted,
    Consent,
    DataExport,
    Device,
    DevicePage,
    Feedback,
    LearningFlag,
    LearningReport,
    LifeEvent,
    LifeEventList,
    LifeEventPage,
    Me,
    ModelPage,
    ModelSummary,
    Notices,
    PendingFeedbackPage,
    Reaction,
    ReviewItem,
    ReviewPage,
    RulePage,
    RuleSummary,
    TemplatePage,
)
from api.schemas.collect import ImportOut, Invite, InvitePage, PersonOut, Progress, SubmissionPage
from api.schemas.common import ApiModel, Envelope
from api.schemas.insights import (
    DoshaList,
    FindingsOut,
    MatchingOut,
    QuestionPage,
    YogaList,
)
from api.schemas.learning import (
    LearningSummary,
    StoredHoroscope,
    StoredPredictionPage,
    Subject,
    SubjectPage,
)
from api.schemas.profiles import ChartPreview, CurrentDasha, DashaTimeline, Profile, ProfilePage
from api.schemas.questions import BacktestRunOut, BacktestRunPage, ValidationOut, ValidationPage
from content.reports.birth import BirthReport
from engine.models import Ashtakavarga, Chart, Panchang, PlaceResult, TransitReport, VargaChart
from horoscope.models import Horoscope
from horoscope.questions.models import Answer


class Health(ApiModel):
    """Liveness."""

    status: str = Field(examples=["ok"])


class Versions(ApiModel):
    """Versions of every component that can change a result."""

    engine_version: str
    ruleset_version: str
    template_version: str
    model_version: str


class PlaceList(ApiModel):
    """Place search results, best first."""

    items: list[PlaceResult]


# fmt: off
class HealthResponse(Envelope): data: Health  # noqa: E701
class VersionResponse(Envelope): data: Versions  # noqa: E701
class PlaceListResponse(Envelope): data: PlaceList  # noqa: E701
class ChartPreviewResponse(Envelope): data: ChartPreview  # noqa: E701
class ProfileResponse(Envelope): data: Profile  # noqa: E701
class ProfilePageResponse(Envelope): data: ProfilePage  # noqa: E701
class ChartResponse(Envelope): data: Chart  # noqa: E701
class VargaChartResponse(Envelope): data: VargaChart  # noqa: E701
class DashaTimelineResponse(Envelope): data: DashaTimeline  # noqa: E701
class CurrentDashaResponse(Envelope): data: CurrentDasha  # noqa: E701
class FindingsResponse(Envelope): data: FindingsOut  # noqa: E701
class YogaListResponse(Envelope): data: YogaList  # noqa: E701
class DoshaListResponse(Envelope): data: DoshaList  # noqa: E701
class AshtakavargaResponse(Envelope): data: Ashtakavarga  # noqa: E701
class TransitsResponse(Envelope): data: TransitReport  # noqa: E701
class HoroscopeResponse(Envelope): data: Horoscope  # noqa: E701
class QuestionAnswerResponse(Envelope): data: Answer  # noqa: E701
class QuestionPageResponse(Envelope): data: QuestionPage  # noqa: E701
class QuestionPreviewResponse(Envelope): data: Answer  # noqa: E701
class BacktestRunResponse(Envelope): data: BacktestRunOut  # noqa: E701
class BacktestRunPageResponse(Envelope): data: BacktestRunPage  # noqa: E701
class PanchangResponse(Envelope): data: Panchang  # noqa: E701
class MatchingResponse(Envelope): data: MatchingOut  # noqa: E701
class LifeEventResponse(Envelope): data: LifeEvent  # noqa: E701
class LifeEventPageResponse(Envelope): data: LifeEventPage  # noqa: E701
class FeedbackResponse(Envelope): data: Feedback  # noqa: E701
class PendingFeedbackPageResponse(Envelope): data: PendingFeedbackPage  # noqa: E701
class ConsentResponse(Envelope): data: Consent  # noqa: E701
class DataExportResponse(Envelope): data: DataExport  # noqa: E701
class DeletionResponse(Envelope): data: AccountDeleted  # noqa: E701
class DeviceResponse(Envelope): data: Device  # noqa: E701
class RulePageResponse(Envelope): data: RulePage  # noqa: E701
class RuleResponse(Envelope): data: RuleSummary  # noqa: E701
class TemplatePageResponse(Envelope): data: TemplatePage  # noqa: E701
class ReviewPageResponse(Envelope): data: ReviewPage  # noqa: E701
class LearningFlagResponse(Envelope): data: LearningFlag  # noqa: E701
class LearningReportResponse(Envelope): data: LearningReport  # noqa: E701
# fmt: on
class LifeEventListResponse(Envelope):
    data: LifeEventList


class ReactionResponse(Envelope):
    data: Reaction


class ReviewItemResponse(Envelope):
    data: ReviewItem


class ModelPageResponse(Envelope):
    data: ModelPage


class ModelResponse(Envelope):
    data: ModelSummary


class SubjectResponse(Envelope):
    data: Subject


class SubjectPageResponse(Envelope):
    data: SubjectPage


class StoredHoroscopeResponse(Envelope):
    data: StoredHoroscope


class StoredPredictionPageResponse(Envelope):
    data: StoredPredictionPage


class LearningSummaryResponse(Envelope):
    data: LearningSummary


class MeResponse(Envelope):
    data: Me


class NoticesResponse(Envelope):
    data: Notices


class DevicePageResponse(Envelope):
    data: DevicePage


class ValidationResponse(Envelope):
    data: ValidationOut


class ValidationPageResponse(Envelope):
    data: ValidationPage


# ---- data collection (accuracy programme, Step 2)


class PersonResponse(Envelope):
    data: PersonOut


class ImportResponse(Envelope):
    data: ImportOut


class InviteResponse(Envelope):
    data: Invite


class InvitePageResponse(Envelope):
    data: InvitePage


class SubmissionPageResponse(Envelope):
    data: SubmissionPage


class ProgressResponse(Envelope):
    data: Progress


# ---- birth-chart report (ADR 0011)


class BirthReportResponse(Envelope):
    data: BirthReport
