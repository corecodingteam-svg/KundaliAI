//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class BirthReport {
  /// Returns a new [BirthReport] instance.
  BirthReport({
    required this.reportVersion,
    required this.language,
    required this.asOf,
    required this.summary,
    this.doshas = const [],
    this.yogas = const [],
    this.sadeSati = const [],
    this.dhaiya = const [],
    this.keyEvents = const [],
    required this.disclaimer,
    required this.remediesDisclaimer,
  });

  String reportVersion;

  String language;

  DateTime asOf;

  ReportSummary summary;

  List<DoshaSection> doshas;

  List<YogaSection> yogas;

  List<SadeSatiOut> sadeSati;

  List<DhaiyaOut> dhaiya;

  List<KeyEventOut> keyEvents;

  String disclaimer;

  String remediesDisclaimer;

  @override
  bool operator ==(Object other) => identical(this, other) || other is BirthReport &&
    other.reportVersion == reportVersion &&
    other.language == language &&
    other.asOf == asOf &&
    other.summary == summary &&
    _deepEquality.equals(other.doshas, doshas) &&
    _deepEquality.equals(other.yogas, yogas) &&
    _deepEquality.equals(other.sadeSati, sadeSati) &&
    _deepEquality.equals(other.dhaiya, dhaiya) &&
    _deepEquality.equals(other.keyEvents, keyEvents) &&
    other.disclaimer == disclaimer &&
    other.remediesDisclaimer == remediesDisclaimer;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (reportVersion.hashCode) +
    (language.hashCode) +
    (asOf.hashCode) +
    (summary.hashCode) +
    (doshas.hashCode) +
    (yogas.hashCode) +
    (sadeSati.hashCode) +
    (dhaiya.hashCode) +
    (keyEvents.hashCode) +
    (disclaimer.hashCode) +
    (remediesDisclaimer.hashCode);

  @override
  String toString() => 'BirthReport[reportVersion=$reportVersion, language=$language, asOf=$asOf, summary=$summary, doshas=$doshas, yogas=$yogas, sadeSati=$sadeSati, dhaiya=$dhaiya, keyEvents=$keyEvents, disclaimer=$disclaimer, remediesDisclaimer=$remediesDisclaimer]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'report_version'] = this.reportVersion;
      json[r'language'] = this.language;
      json[r'as_of'] = _dateFormatter.format(this.asOf.toUtc());
      json[r'summary'] = this.summary;
      json[r'doshas'] = this.doshas;
      json[r'yogas'] = this.yogas;
      json[r'sade_sati'] = this.sadeSati;
      json[r'dhaiya'] = this.dhaiya;
      json[r'key_events'] = this.keyEvents;
      json[r'disclaimer'] = this.disclaimer;
      json[r'remedies_disclaimer'] = this.remediesDisclaimer;
    return json;
  }

  /// Returns a new [BirthReport] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static BirthReport? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "BirthReport[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "BirthReport[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return BirthReport(
        reportVersion: mapValueOfType<String>(json, r'report_version')!,
        language: mapValueOfType<String>(json, r'language')!,
        asOf: mapDateTime(json, r'as_of', r'')!,
        summary: ReportSummary.fromJson(json[r'summary'])!,
        doshas: DoshaSection.listFromJson(json[r'doshas']),
        yogas: YogaSection.listFromJson(json[r'yogas']),
        sadeSati: SadeSatiOut.listFromJson(json[r'sade_sati']),
        dhaiya: DhaiyaOut.listFromJson(json[r'dhaiya']),
        keyEvents: KeyEventOut.listFromJson(json[r'key_events']),
        disclaimer: mapValueOfType<String>(json, r'disclaimer')!,
        remediesDisclaimer: mapValueOfType<String>(json, r'remedies_disclaimer')!,
      );
    }
    return null;
  }

  static List<BirthReport> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <BirthReport>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = BirthReport.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, BirthReport> mapFromJson(dynamic json) {
    final map = <String, BirthReport>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = BirthReport.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of BirthReport-objects as value to a dart map
  static Map<String, List<BirthReport>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<BirthReport>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = BirthReport.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'report_version',
    'language',
    'as_of',
    'summary',
    'doshas',
    'yogas',
    'sade_sati',
    'dhaiya',
    'key_events',
    'disclaimer',
    'remedies_disclaimer',
  };
}

