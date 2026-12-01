//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LocalizedFindings {
  /// Returns a new [LocalizedFindings] instance.
  LocalizedFindings({
    required this.engineVersion,
    required this.rulesetVersion,
    required this.settings,
    this.active = const [],
    this.lifeAreaScores = const {},
    this.doshas = const [],
    this.remedies = const [],
    this.disclaimerKey = 'disclaimer.guidance',
    this.lifeAreas = const [],
    required this.disclaimer,
    required this.remediesDisclaimer,
    required this.language,
    required this.templateVersion,
  });

  String engineVersion;

  String rulesetVersion;

  RuleSettings settings;

  List<LocalizedRule> active;

  /// 0-100 per life area (50 = neutral)
  Map<String, int> lifeAreaScores;

  List<LocalizedDosha> doshas;

  List<LocalizedRemedy> remedies;

  String disclaimerKey;

  List<LifeAreaSummary> lifeAreas;

  String disclaimer;

  String remediesDisclaimer;

  String language;

  String templateVersion;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LocalizedFindings &&
    other.engineVersion == engineVersion &&
    other.rulesetVersion == rulesetVersion &&
    other.settings == settings &&
    _deepEquality.equals(other.active, active) &&
    _deepEquality.equals(other.lifeAreaScores, lifeAreaScores) &&
    _deepEquality.equals(other.doshas, doshas) &&
    _deepEquality.equals(other.remedies, remedies) &&
    other.disclaimerKey == disclaimerKey &&
    _deepEquality.equals(other.lifeAreas, lifeAreas) &&
    other.disclaimer == disclaimer &&
    other.remediesDisclaimer == remediesDisclaimer &&
    other.language == language &&
    other.templateVersion == templateVersion;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (engineVersion.hashCode) +
    (rulesetVersion.hashCode) +
    (settings.hashCode) +
    (active.hashCode) +
    (lifeAreaScores.hashCode) +
    (doshas.hashCode) +
    (remedies.hashCode) +
    (disclaimerKey.hashCode) +
    (lifeAreas.hashCode) +
    (disclaimer.hashCode) +
    (remediesDisclaimer.hashCode) +
    (language.hashCode) +
    (templateVersion.hashCode);

  @override
  String toString() => 'LocalizedFindings[engineVersion=$engineVersion, rulesetVersion=$rulesetVersion, settings=$settings, active=$active, lifeAreaScores=$lifeAreaScores, doshas=$doshas, remedies=$remedies, disclaimerKey=$disclaimerKey, lifeAreas=$lifeAreas, disclaimer=$disclaimer, remediesDisclaimer=$remediesDisclaimer, language=$language, templateVersion=$templateVersion]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'engine_version'] = this.engineVersion;
      json[r'ruleset_version'] = this.rulesetVersion;
      json[r'settings'] = this.settings;
      json[r'active'] = this.active;
      json[r'life_area_scores'] = this.lifeAreaScores;
      json[r'doshas'] = this.doshas;
      json[r'remedies'] = this.remedies;
      json[r'disclaimer_key'] = this.disclaimerKey;
      json[r'life_areas'] = this.lifeAreas;
      json[r'disclaimer'] = this.disclaimer;
      json[r'remedies_disclaimer'] = this.remediesDisclaimer;
      json[r'language'] = this.language;
      json[r'template_version'] = this.templateVersion;
    return json;
  }

  /// Returns a new [LocalizedFindings] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LocalizedFindings? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LocalizedFindings[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LocalizedFindings[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LocalizedFindings(
        engineVersion: mapValueOfType<String>(json, r'engine_version')!,
        rulesetVersion: mapValueOfType<String>(json, r'ruleset_version')!,
        settings: RuleSettings.fromJson(json[r'settings'])!,
        active: LocalizedRule.listFromJson(json[r'active']),
        lifeAreaScores: mapCastOfType<String, int>(json, r'life_area_scores')!,
        doshas: LocalizedDosha.listFromJson(json[r'doshas']),
        remedies: LocalizedRemedy.listFromJson(json[r'remedies']),
        disclaimerKey: mapValueOfType<String>(json, r'disclaimer_key') ?? 'disclaimer.guidance',
        lifeAreas: LifeAreaSummary.listFromJson(json[r'life_areas']),
        disclaimer: mapValueOfType<String>(json, r'disclaimer')!,
        remediesDisclaimer: mapValueOfType<String>(json, r'remedies_disclaimer')!,
        language: mapValueOfType<String>(json, r'language')!,
        templateVersion: mapValueOfType<String>(json, r'template_version')!,
      );
    }
    return null;
  }

  static List<LocalizedFindings> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LocalizedFindings>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LocalizedFindings.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LocalizedFindings> mapFromJson(dynamic json) {
    final map = <String, LocalizedFindings>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LocalizedFindings.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LocalizedFindings-objects as value to a dart map
  static Map<String, List<LocalizedFindings>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LocalizedFindings>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LocalizedFindings.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'engine_version',
    'ruleset_version',
    'settings',
    'active',
    'life_area_scores',
    'doshas',
    'remedies',
    'life_areas',
    'disclaimer',
    'remedies_disclaimer',
    'language',
    'template_version',
  };
}

