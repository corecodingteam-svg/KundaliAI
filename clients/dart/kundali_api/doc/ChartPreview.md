# kundali_api.model.ChartPreview

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**chart** | [**Chart**](Chart.md) |  | 
**vargas** | [**List<VargaChart>**](VargaChart.md) |  | [default to const []]
**vargottama** | **List<String>** | \"lagna\" and/or planet keys that are vargottama | [default to const []]
**dasha** | [**DashaBlock**](DashaBlock.md) |  | 
**panchangAtBirth** | [**Panchang**](Panchang.md) | Hindu day (sunrise to sunrise) containing the birth; null without a sunrise | 
**transits** | [**TransitReport**](TransitReport.md) | Gochar at `at`, incl. Sade Sati / Dhaiya | 
**ashtakavarga** | [**Ashtakavarga**](Ashtakavarga.md) |  | 
**findings** | [**LocalizedFindings**](LocalizedFindings.md) | Rule-engine findings with names, interpretations, reasons and remedies in the response language (library weights; admin overrides apply from Stage 8) | 
**disclaimer** | **String** | Guidance-only disclaimer for findings and remedies | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


