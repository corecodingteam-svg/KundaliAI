//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class TransitReport {
  /// Returns a new [TransitReport] instance.
  TransitReport({
    required this.at,
    required this.settings,
    this.positions = const [],
    required this.saturn,
  });

  DateTime at;

  ChartSettings settings;

  List<NatalTransit> positions;

  SaturnStatus saturn;

  @override
  bool operator ==(Object other) => identical(this, other) || other is TransitReport &&
    other.at == at &&
    other.settings == settings &&
    _deepEquality.equals(other.positions, positions) &&
    other.saturn == saturn;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (at.hashCode) +
    (settings.hashCode) +
    (positions.hashCode) +
    (saturn.hashCode);

  @override
  String toString() => 'TransitReport[at=$at, settings=$settings, positions=$positions, saturn=$saturn]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'at'] = this.at.toUtc().toIso8601String();
      json[r'settings'] = this.settings;
      json[r'positions'] = this.positions;
      json[r'saturn'] = this.saturn;
    return json;
  }

  /// Returns a new [TransitReport] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static TransitReport? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "TransitReport[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "TransitReport[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return TransitReport(
        at: mapDateTime(json, r'at', r'')!,
        settings: ChartSettings.fromJson(json[r'settings'])!,
        positions: NatalTransit.listFromJson(json[r'positions']),
        saturn: SaturnStatus.fromJson(json[r'saturn'])!,
      );
    }
    return null;
  }

  static List<TransitReport> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <TransitReport>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = TransitReport.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, TransitReport> mapFromJson(dynamic json) {
    final map = <String, TransitReport>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = TransitReport.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of TransitReport-objects as value to a dart map
  static Map<String, List<TransitReport>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<TransitReport>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = TransitReport.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'at',
    'settings',
    'positions',
    'saturn',
  };
}

