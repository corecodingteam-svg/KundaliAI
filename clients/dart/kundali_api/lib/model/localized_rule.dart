//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LocalizedRule {
  /// Returns a new [LocalizedRule] instance.
  LocalizedRule({
    required this.ruleId,
    required this.family,
    required this.nameKey,
    required this.nature,
    this.lifeAreas = const [],
    required this.strength,
    required this.weight,
    this.planets = const [],
    this.reasons = const [],
    this.cancelled = false,
    this.cancellationKeys = const [],
    this.cancellationReasons = const [],
    this.activation = const [],
    required this.source_,
    required this.name,
    required this.familyName,
    required this.strengthLevel,
    required this.interpretation,
    required this.timing,
    this.reasonTexts = const [],
    this.cancellationTexts = const [],
  });

  String ruleId;

  String family;

  String nameKey;

  String nature;

  List<String> lifeAreas;

  /// Minimum value: 0.0
  /// Maximum value: 1.0
  num strength;

  /// Minimum value: 0.0
  /// Maximum value: 1.0
  num weight;

  List<String> planets;

  /// Why the rule matched (translatable messages)
  List<Msg> reasons;

  bool cancelled;

  List<String> cancellationKeys;

  /// Cancelling factors (shown, never hidden)
  List<Msg> cancellationReasons;

  List<ActivationWindow> activation;

  ModelSource source_;

  String name;

  String familyName;

  /// strong / moderate / weak
  String strengthLevel;

  String interpretation;

  /// Next activating dasha period, if any
  String? timing;

  List<String> reasonTexts;

  List<String> cancellationTexts;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LocalizedRule &&
    other.ruleId == ruleId &&
    other.family == family &&
    other.nameKey == nameKey &&
    other.nature == nature &&
    _deepEquality.equals(other.lifeAreas, lifeAreas) &&
    other.strength == strength &&
    other.weight == weight &&
    _deepEquality.equals(other.planets, planets) &&
    _deepEquality.equals(other.reasons, reasons) &&
    other.cancelled == cancelled &&
    _deepEquality.equals(other.cancellationKeys, cancellationKeys) &&
    _deepEquality.equals(other.cancellationReasons, cancellationReasons) &&
    _deepEquality.equals(other.activation, activation) &&
    other.source_ == source_ &&
    other.name == name &&
    other.familyName == familyName &&
    other.strengthLevel == strengthLevel &&
    other.interpretation == interpretation &&
    other.timing == timing &&
    _deepEquality.equals(other.reasonTexts, reasonTexts) &&
    _deepEquality.equals(other.cancellationTexts, cancellationTexts);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (ruleId.hashCode) +
    (family.hashCode) +
    (nameKey.hashCode) +
    (nature.hashCode) +
    (lifeAreas.hashCode) +
    (strength.hashCode) +
    (weight.hashCode) +
    (planets.hashCode) +
    (reasons.hashCode) +
    (cancelled.hashCode) +
    (cancellationKeys.hashCode) +
    (cancellationReasons.hashCode) +
    (activation.hashCode) +
    (source_.hashCode) +
    (name.hashCode) +
    (familyName.hashCode) +
    (strengthLevel.hashCode) +
    (interpretation.hashCode) +
    (timing == null ? 0 : timing!.hashCode) +
    (reasonTexts.hashCode) +
    (cancellationTexts.hashCode);

  @override
  String toString() => 'LocalizedRule[ruleId=$ruleId, family=$family, nameKey=$nameKey, nature=$nature, lifeAreas=$lifeAreas, strength=$strength, weight=$weight, planets=$planets, reasons=$reasons, cancelled=$cancelled, cancellationKeys=$cancellationKeys, cancellationReasons=$cancellationReasons, activation=$activation, source_=$source_, name=$name, familyName=$familyName, strengthLevel=$strengthLevel, interpretation=$interpretation, timing=$timing, reasonTexts=$reasonTexts, cancellationTexts=$cancellationTexts]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'rule_id'] = this.ruleId;
      json[r'family'] = this.family;
      json[r'name_key'] = this.nameKey;
      json[r'nature'] = this.nature;
      json[r'life_areas'] = this.lifeAreas;
      json[r'strength'] = this.strength;
      json[r'weight'] = this.weight;
      json[r'planets'] = this.planets;
      json[r'reasons'] = this.reasons;
      json[r'cancelled'] = this.cancelled;
      json[r'cancellation_keys'] = this.cancellationKeys;
      json[r'cancellation_reasons'] = this.cancellationReasons;
      json[r'activation'] = this.activation;
      json[r'source'] = this.source_;
      json[r'name'] = this.name;
      json[r'family_name'] = this.familyName;
      json[r'strength_level'] = this.strengthLevel;
      json[r'interpretation'] = this.interpretation;
    if (this.timing != null) {
      json[r'timing'] = this.timing;
    } else {
      json[r'timing'] = null;
    }
      json[r'reason_texts'] = this.reasonTexts;
      json[r'cancellation_texts'] = this.cancellationTexts;
    return json;
  }

  /// Returns a new [LocalizedRule] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LocalizedRule? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LocalizedRule[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LocalizedRule[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LocalizedRule(
        ruleId: mapValueOfType<String>(json, r'rule_id')!,
        family: mapValueOfType<String>(json, r'family')!,
        nameKey: mapValueOfType<String>(json, r'name_key')!,
        nature: mapValueOfType<String>(json, r'nature')!,
        lifeAreas: json[r'life_areas'] is Iterable
            ? (json[r'life_areas'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        strength: num.parse('${json[r'strength']}'),
        weight: num.parse('${json[r'weight']}'),
        planets: json[r'planets'] is Iterable
            ? (json[r'planets'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        reasons: Msg.listFromJson(json[r'reasons']),
        cancelled: mapValueOfType<bool>(json, r'cancelled') ?? false,
        cancellationKeys: json[r'cancellation_keys'] is Iterable
            ? (json[r'cancellation_keys'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        cancellationReasons: Msg.listFromJson(json[r'cancellation_reasons']),
        activation: ActivationWindow.listFromJson(json[r'activation']),
        source_: ModelSource.fromJson(json[r'source'])!,
        name: mapValueOfType<String>(json, r'name')!,
        familyName: mapValueOfType<String>(json, r'family_name')!,
        strengthLevel: mapValueOfType<String>(json, r'strength_level')!,
        interpretation: mapValueOfType<String>(json, r'interpretation')!,
        timing: mapValueOfType<String>(json, r'timing'),
        reasonTexts: json[r'reason_texts'] is Iterable
            ? (json[r'reason_texts'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        cancellationTexts: json[r'cancellation_texts'] is Iterable
            ? (json[r'cancellation_texts'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<LocalizedRule> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LocalizedRule>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LocalizedRule.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LocalizedRule> mapFromJson(dynamic json) {
    final map = <String, LocalizedRule>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LocalizedRule.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LocalizedRule-objects as value to a dart map
  static Map<String, List<LocalizedRule>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LocalizedRule>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LocalizedRule.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'rule_id',
    'family',
    'name_key',
    'nature',
    'life_areas',
    'strength',
    'weight',
    'planets',
    'reasons',
    'source',
    'name',
    'family_name',
    'strength_level',
    'interpretation',
    'timing',
    'reason_texts',
    'cancellation_texts',
  };
}

