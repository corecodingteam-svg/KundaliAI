//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ChartPreview {
  /// Returns a new [ChartPreview] instance.
  ChartPreview({
    required this.chart,
    this.vargas = const [],
    this.vargottama = const [],
    required this.dasha,
    required this.panchangAtBirth,
    required this.transits,
    required this.ashtakavarga,
    required this.findings,
    required this.disclaimer,
  });

  Chart chart;

  List<VargaChart> vargas;

  /// \"lagna\" and/or planet keys that are vargottama
  List<String> vargottama;

  DashaBlock dasha;

  /// Hindu day (sunrise to sunrise) containing the birth; null without a sunrise
  Panchang? panchangAtBirth;

  /// Gochar at `at`, incl. Sade Sati / Dhaiya
  TransitReport transits;

  Ashtakavarga ashtakavarga;

  /// Rule-engine findings with names, interpretations, reasons and remedies in the response language (library weights; admin overrides apply from Stage 8)
  LocalizedFindings findings;

  /// Guidance-only disclaimer for findings and remedies
  String disclaimer;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ChartPreview &&
    other.chart == chart &&
    _deepEquality.equals(other.vargas, vargas) &&
    _deepEquality.equals(other.vargottama, vargottama) &&
    other.dasha == dasha &&
    other.panchangAtBirth == panchangAtBirth &&
    other.transits == transits &&
    other.ashtakavarga == ashtakavarga &&
    other.findings == findings &&
    other.disclaimer == disclaimer;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (chart.hashCode) +
    (vargas.hashCode) +
    (vargottama.hashCode) +
    (dasha.hashCode) +
    (panchangAtBirth == null ? 0 : panchangAtBirth!.hashCode) +
    (transits.hashCode) +
    (ashtakavarga.hashCode) +
    (findings.hashCode) +
    (disclaimer.hashCode);

  @override
  String toString() => 'ChartPreview[chart=$chart, vargas=$vargas, vargottama=$vargottama, dasha=$dasha, panchangAtBirth=$panchangAtBirth, transits=$transits, ashtakavarga=$ashtakavarga, findings=$findings, disclaimer=$disclaimer]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'chart'] = this.chart;
      json[r'vargas'] = this.vargas;
      json[r'vargottama'] = this.vargottama;
      json[r'dasha'] = this.dasha;
    if (this.panchangAtBirth != null) {
      json[r'panchang_at_birth'] = this.panchangAtBirth;
    } else {
      json[r'panchang_at_birth'] = null;
    }
      json[r'transits'] = this.transits;
      json[r'ashtakavarga'] = this.ashtakavarga;
      json[r'findings'] = this.findings;
      json[r'disclaimer'] = this.disclaimer;
    return json;
  }

  /// Returns a new [ChartPreview] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ChartPreview? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ChartPreview[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ChartPreview[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ChartPreview(
        chart: Chart.fromJson(json[r'chart'])!,
        vargas: VargaChart.listFromJson(json[r'vargas']),
        vargottama: json[r'vargottama'] is Iterable
            ? (json[r'vargottama'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        dasha: DashaBlock.fromJson(json[r'dasha'])!,
        panchangAtBirth: Panchang.fromJson(json[r'panchang_at_birth']),
        transits: TransitReport.fromJson(json[r'transits'])!,
        ashtakavarga: Ashtakavarga.fromJson(json[r'ashtakavarga'])!,
        findings: LocalizedFindings.fromJson(json[r'findings'])!,
        disclaimer: mapValueOfType<String>(json, r'disclaimer')!,
      );
    }
    return null;
  }

  static List<ChartPreview> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ChartPreview>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ChartPreview.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ChartPreview> mapFromJson(dynamic json) {
    final map = <String, ChartPreview>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ChartPreview.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ChartPreview-objects as value to a dart map
  static Map<String, List<ChartPreview>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ChartPreview>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ChartPreview.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'chart',
    'vargas',
    'vargottama',
    'dasha',
    'panchang_at_birth',
    'transits',
    'ashtakavarga',
    'findings',
    'disclaimer',
  };
}

