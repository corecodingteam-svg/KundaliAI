# kundali_api.model.LocalizedFindings

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**engineVersion** | **String** |  | 
**rulesetVersion** | **String** |  | 
**settings** | [**RuleSettings**](RuleSettings.md) |  | 
**active** | [**List<LocalizedRule>**](LocalizedRule.md) |  | [default to const []]
**lifeAreaScores** | **Map<String, int>** | 0-100 per life area (50 = neutral) | [default to const {}]
**doshas** | [**List<LocalizedDosha>**](LocalizedDosha.md) |  | [default to const []]
**remedies** | [**List<LocalizedRemedy>**](LocalizedRemedy.md) |  | [default to const []]
**disclaimerKey** | **String** |  | [optional] [default to 'disclaimer.guidance']
**lifeAreas** | [**List<LifeAreaSummary>**](LifeAreaSummary.md) |  | [default to const []]
**disclaimer** | **String** |  | 
**remediesDisclaimer** | **String** |  | 
**language** | **String** |  | 
**templateVersion** | **String** |  | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


