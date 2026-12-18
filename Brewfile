require "json"

profiles = %w[shared macos].map do |name|
  path = File.join(__dir__, "profiles", "#{name}.json")
  JSON.parse(File.read(path))
end

groups = ENV.fetch("HOMEBREW_DOTFILES_GROUPS", "").split
if groups.empty?
  groups = profiles.flat_map { |profile| profile.fetch("default") }
end

available = profiles.flat_map { |profile| profile.fetch("groups").keys }
unknown = groups - available
raise "Unknown macOS groups: #{unknown.join(', ')}" unless unknown.empty?

items = Hash.new { |hash, kind| hash[kind] = [] }
profiles.each do |profile|
  groups.each do |group|
    entries = profile.fetch("groups").fetch(group, {})
    entries.each do |kind, names|
      items[kind] |= names
    end
  end
end

items["taps"].each do |name|
  if %w[derailed/k9s metalbear-co/mirrord].include?(name)
    tap name
  else
    tap name, trusted: true
  end
end

items["packages"].each do |name|
  case name
  when "colima" then brew name, restart_service: :changed
  when "hashicorp/tap/terraform" then brew name, link: false, trusted: true
  when "derailed/k9s/k9s" then brew name, trusted: true
  else brew name
  end
end

items["casks"].each { |name| cask name }
items["go"].each { |name| go name }
items["krew"].each { |name| krew name }
items["npm"].each { |name| npm name }
