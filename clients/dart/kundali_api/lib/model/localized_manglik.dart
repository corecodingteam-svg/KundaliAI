//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LocalizedManglik {
  /// Returns a new [LocalizedManglik] instance.
  LocalizedManglik({
    required this.status,
    required this.severity,
    required this.references,
    this.cancellationTexts = const [],
  });

  String status;

  String severity;

  String references;

  List<String> cancellationTexts;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LocalizedManglik &&
    other.status == status &&
    other.severity == severity &&
    other.references == references &&
    _deepEquality.equals(other.cancellationTexts, cancellationTexts);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (status.hashCode) +
    (severity.hashCode) +
    (references.hashCode) +
    (cancellationTexts.hashCode);

  @override
  String toString() => 'LocalizedManglik[status=$status, severity=$severity, references=$references, cancellationTexts=$cancellationTexts]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'status'] = this.status;
      json[r'severity'] = this.severity;
      json[r'references'] = this.references;
      json[r'cancellation_texts'] = this.cancellationTexts;
    return json;
  }

  /// Returns a new [LocalizedManglik] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LocalizedManglik? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LocalizedManglik[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LocalizedManglik[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LocalizedManglik(
        status: mapValueOfType<String>(json, r'status')!,
        severity: mapValueOfType<String>(json, r'severity')!,
        references: mapValueOfType<String>(json, r'references')!,
        cancellationTexts: json[r'cancellation_texts'] is Iterable
            ? (json[r'cancellation_texts'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<LocalizedManglik> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LocalizedManglik>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LocalizedManglik.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LocalizedManglik> mapFromJson(dynamic json) {
    final map = <String, LocalizedManglik>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LocalizedManglik.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LocalizedManglik-objects as value to a dart map
  static Map<String, List<LocalizedManglik>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LocalizedManglik>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LocalizedManglik.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'status',
    'severity',
    'references',
    'cancellation_texts',
  };
}

