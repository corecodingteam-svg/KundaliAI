//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ReportRule {
  /// Returns a new [ReportRule] instance.
  ReportRule({
    required this.ruleId,
    required this.name,
    required this.strength,
    required this.strengthLevel,
    required this.cancelled,
    required this.notable,
    required this.secondary,
    this.planets = const [],
    this.reasons = const [],
    this.cancellations = const [],
    required this.interpretation,
    required this.timing,
    required this.source_,
  });

  String ruleId;

  String name;

  /// Minimum value: 0.0
  /// Maximum value: 1.0
  num strength;

  /// strong / moderate / weak / cancelled
  String strengthLevel;

  bool cancelled;

  bool notable;

  /// Shown, never notable (e.g. Mahapurusha from the Moon)
  bool secondary;

  List<String> planets;

  List<String> reasons;

  List<String> cancellations;

  String interpretation;

  /// Next activating dasha period, if any
  String? timing;

  String source_;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ReportRule &&
    other.ruleId == ruleId &&
    other.name == name &&
    other.strength == strength &&
    other.strengthLevel == strengthLevel &&
    other.cancelled == cancelled &&
    other.notable == notable &&
    other.secondary == secondary &&
    _deepEquality.equals(other.planets, planets) &&
    _deepEquality.equals(other.reasons, reasons) &&
    _deepEquality.equals(other.cancellations, cancellations) &&
    other.interpretation == interpretation &&
    other.timing == timing &&
    other.source_ == source_;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (ruleId.hashCode) +
    (name.hashCode) +
    (strength.hashCode) +
    (strengthLevel.hashCode) +
    (cancelled.hashCode) +
    (notable.hashCode) +
    (secondary.hashCode) +
    (planets.hashCode) +
    (reasons.hashCode) +
    (cancellations.hashCode) +
    (interpretation.hashCode) +
    (timing == null ? 0 : timing!.hashCode) +
    (source_.hashCode);

  @override
  String toString() => 'ReportRule[ruleId=$ruleId, name=$name, strength=$strength, strengthLevel=$strengthLevel, cancelled=$cancelled, notable=$notable, secondary=$secondary, planets=$planets, reasons=$reasons, cancellations=$cancellations, interpretation=$interpretation, timing=$timing, source_=$source_]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'rule_id'] = this.ruleId;
      json[r'name'] = this.name;
      json[r'strength'] = this.strength;
      json[r'strength_level'] = this.strengthLevel;
      json[r'cancelled'] = this.cancelled;
      json[r'notable'] = this.notable;
      json[r'secondary'] = this.secondary;
      json[r'planets'] = this.planets;
      json[r'reasons'] = this.reasons;
      json[r'cancellations'] = this.cancellations;
      json[r'interpretation'] = this.interpretation;
    if (this.timing != null) {
      json[r'timing'] = this.timing;
    } else {
      json[r'timing'] = null;
    }
      json[r'source'] = this.source_;
    return json;
  }

  /// Returns a new [ReportRule] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ReportRule? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ReportRule[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ReportRule[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ReportRule(
        ruleId: mapValueOfType<String>(json, r'rule_id')!,
        name: mapValueOfType<String>(json, r'name')!,
        strength: num.parse('${json[r'strength']}'),
        strengthLevel: mapValueOfType<String>(json, r'strength_level')!,
        cancelled: mapValueOfType<bool>(json, r'cancelled')!,
        notable: mapValueOfType<bool>(json, r'notable')!,
        secondary: mapValueOfType<bool>(json, r'secondary')!,
        planets: json[r'planets'] is Iterable
            ? (json[r'planets'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        reasons: json[r'reasons'] is Iterable
            ? (json[r'reasons'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        cancellations: json[r'cancellations'] is Iterable
            ? (json[r'cancellations'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        interpretation: mapValueOfType<String>(json, r'interpretation')!,
        timing: mapValueOfType<String>(json, r'timing'),
        source_: mapValueOfType<String>(json, r'source')!,
      );
    }
    return null;
  }

  static List<ReportRule> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReportRule>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReportRule.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ReportRule> mapFromJson(dynamic json) {
    final map = <String, ReportRule>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ReportRule.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ReportRule-objects as value to a dart map
  static Map<String, List<ReportRule>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ReportRule>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ReportRule.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'rule_id',
    'name',
    'strength',
    'strength_level',
    'cancelled',
    'notable',
    'secondary',
    'planets',
    'reasons',
    'cancellations',
    'interpretation',
    'timing',
    'source',
  };
}

