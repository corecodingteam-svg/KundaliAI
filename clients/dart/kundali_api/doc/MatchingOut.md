# kundali_api.model.MatchingOut

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**settings** | [**MatchingSettings**](MatchingSettings.md) |  | 
**tablesVersion** | **String** | Version of the Vashya/Yoni/Gana data tables | 
**total** | **num** | Displayed total (per settings.display_score) | 
**totalRaw** | **num** |  | 
**totalAfterCancellation** | **num** |  | 
**maxTotal** | **num** |  | [optional] [default to 36.0]
**kootas** | [**List<KootaResult>**](KootaResult.md) |  | [default to const []]
**brideManglik** | [**ManglikResult**](ManglikResult.md) |  | 
**groomManglik** | [**ManglikResult**](ManglikResult.md) |  | 
**manglikCancelledByBoth** | **bool** |  | 
**verdictKey** | **String** | i18n key, e.g. matching.verdict.good | 
**flags** | **List<String>** | Always present for an uncancelled Nadi or Bhakoot dosha, whatever the total | [default to const []]
**text** | [**MatchingText**](MatchingText.md) | Koota names and explanations, verdict, flags, Manglik | 
**disclaimer** | **String** | Guidance-only disclaimer in the response language (always present) | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


