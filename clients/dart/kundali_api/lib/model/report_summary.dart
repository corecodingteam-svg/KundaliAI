//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ReportSummary {
  /// Returns a new [ReportSummary] instance.
  ReportSummary({
    required this.doshasPresent,
    required this.doshasMild,
    required this.doshasCancelled,
    required this.yogasPresent,
    required this.yogasNotable,
    required this.sadeSatiNow,
    required this.sadeSatiText,
    required this.nextEvent,
  });

  int doshasPresent;

  int doshasMild;

  int doshasCancelled;

  int yogasPresent;

  int yogasNotable;

  bool sadeSatiNow;

  String sadeSatiText;

  String? nextEvent;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ReportSummary &&
    other.doshasPresent == doshasPresent &&
    other.doshasMild == doshasMild &&
    other.doshasCancelled == doshasCancelled &&
    other.yogasPresent == yogasPresent &&
    other.yogasNotable == yogasNotable &&
    other.sadeSatiNow == sadeSatiNow &&
    other.sadeSatiText == sadeSatiText &&
    other.nextEvent == nextEvent;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (doshasPresent.hashCode) +
    (doshasMild.hashCode) +
    (doshasCancelled.hashCode) +
    (yogasPresent.hashCode) +
    (yogasNotable.hashCode) +
    (sadeSatiNow.hashCode) +
    (sadeSatiText.hashCode) +
    (nextEvent == null ? 0 : nextEvent!.hashCode);

  @override
  String toString() => 'ReportSummary[doshasPresent=$doshasPresent, doshasMild=$doshasMild, doshasCancelled=$doshasCancelled, yogasPresent=$yogasPresent, yogasNotable=$yogasNotable, sadeSatiNow=$sadeSatiNow, sadeSatiText=$sadeSatiText, nextEvent=$nextEvent]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'doshas_present'] = this.doshasPresent;
      json[r'doshas_mild'] = this.doshasMild;
      json[r'doshas_cancelled'] = this.doshasCancelled;
      json[r'yogas_present'] = this.yogasPresent;
      json[r'yogas_notable'] = this.yogasNotable;
      json[r'sade_sati_now'] = this.sadeSatiNow;
      json[r'sade_sati_text'] = this.sadeSatiText;
    if (this.nextEvent != null) {
      json[r'next_event'] = this.nextEvent;
    } else {
      json[r'next_event'] = null;
    }
    return json;
  }

  /// Returns a new [ReportSummary] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ReportSummary? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ReportSummary[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ReportSummary[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ReportSummary(
        doshasPresent: mapValueOfType<int>(json, r'doshas_present')!,
        doshasMild: mapValueOfType<int>(json, r'doshas_mild')!,
        doshasCancelled: mapValueOfType<int>(json, r'doshas_cancelled')!,
        yogasPresent: mapValueOfType<int>(json, r'yogas_present')!,
        yogasNotable: mapValueOfType<int>(json, r'yogas_notable')!,
        sadeSatiNow: mapValueOfType<bool>(json, r'sade_sati_now')!,
        sadeSatiText: mapValueOfType<String>(json, r'sade_sati_text')!,
        nextEvent: mapValueOfType<String>(json, r'next_event'),
      );
    }
    return null;
  }

  static List<ReportSummary> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReportSummary>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReportSummary.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ReportSummary> mapFromJson(dynamic json) {
    final map = <String, ReportSummary>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ReportSummary.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ReportSummary-objects as value to a dart map
  static Map<String, List<ReportSummary>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ReportSummary>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ReportSummary.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'doshas_present',
    'doshas_mild',
    'doshas_cancelled',
    'yogas_present',
    'yogas_notable',
    'sade_sati_now',
    'sade_sati_text',
    'next_event',
  };
}

